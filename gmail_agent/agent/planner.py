import json
import logging
from agent.brain import write_email_content, rewrite_email_content
from gmail import reader, sender, labels, filters, search, drafts, deleter
from memory.memory import MemorySystem
from utils.proof import save_proof
import datetime

def ask_approval(message):
    """Ask the user for yes/no approval before doing risky actions."""
    print(f"\n⚠️  {message}")
    answer = input("Shall I proceed? (yes/no): ").strip().lower()
    return answer in ['yes', 'y']

def execute_plan(service, memory_sys, intent_dict):
    """
    Takes the JSON intent from the brain and calls the right gmail/ file.
    """
    if not intent_dict:
        print("I didn't understand the command. Please try again.")
        return

    action = intent_dict.get("action", "").upper()
    params = intent_dict.get("parameters", {})

    print(f"\n[Agent Planner] Recognized Action: {action}")
    print(f"[Agent Planner] Parameters: {json.dumps(params, indent=2)}\n")

    try:
        if action == "READ":
            sender_email = params.get("sender", "")
            unread = params.get("unread_only", False)
            
            if unread:
                emails = reader.read_unread_emails(service)
            elif sender_email:
                emails = reader.read_from_sender(service, sender_email)
            else:
                emails = reader.read_inbox(service)
                
            print(f"Found {len(emails)} emails.")
            for em in emails:
                print(f"- From: {em['sender']}")
                print(f"  Subject: {em['subject']}")
                print(f"  Summary: {em['summary']}\n")
                
            save_proof("READ_EMAILS", f"Read {len(emails)} emails. Params: {params}")

        elif action == "SEND":
            # 1. Map Single-Pass LLM Extraction
            recipient_name = params.get("recipient_name", "")
            to_email = params.get("recipient_email", params.get("to", ""))
            topic = params.get("topic", "")
            email_type = params.get("email_type", "FRIENDLY")
            recipient_relation = params.get("recipient_relation", "")

            # 2. Build Automated Memory Fallbacks
            if not to_email and recipient_name:
                # Check memory first
                to_email = memory_sys.get_contact(recipient_name)
                
                # If missing, autonomously search emails to find contact info
                if not to_email:
                    print(f"Resolving email for {recipient_name} via search...")
                    search_results = search.search_emails(service, keyword=recipient_name, max_results=3)
                    
                    import re
                    email_pattern = r'[a-zA-Z0-9_.+-]+@[a-zA-Z0-9-]+\.[a-zA-Z0-9-.]+'
                    for res in search_results:
                        found_emails = re.findall(email_pattern, res['snippet'])
                        if found_emails:
                            to_email = found_emails[0]
                            print(f"Found email in snippets: {to_email}")
                            memory_sys.add_contact(recipient_name, to_email)
                            break
            
            # 3. Last resort prompt if still missing
            if not to_email:
                to_email = input(f"I couldn't find an email for {recipient_name or 'the recipient'}. What is their email address? ").strip()
                if recipient_name and to_email:
                    memory_sys.add_contact(recipient_name, to_email)

            # 4. Fetch Contextual History and Threading IDs
            context_history = ""
            thread_id = None
            message_id = None
            
            if to_email:
                print(f"Fetching recent context for {to_email}...")
                ctx = reader.get_latest_context_for_contact(service, to_email)
                if ctx:
                    context_history = f"SUBJECT: {ctx['Subject']}\nDATE: {ctx['Date']}\nCONTENT: {ctx['Body']}"
                    thread_id = ctx.get('thread_id')
                    message_id = ctx.get('message_id')
                    print(f"Context found. Threading enabled (Thread ID: {thread_id})")

            # Get sender profile context without interrogation
            my_profile = memory_sys.get_profile()
            sender_email = my_profile.get("email", "me@example.com")
            if not my_profile.get("name"): my_profile["name"] = "User"
            
            # 5. Drafting email with Ollama
            print("\nDrafting email with Ollama...")
            draft_content = write_email_content(topic, email_type, recipient_name, recipient_relation, my_profile, context_history)
            
            subject = "No Subject"
            body = draft_content
            if draft_content.startswith("Subject:"):
                parts = draft_content.split('\n', 1)
                subject = parts[0].replace("Subject:", "").strip()
                body = parts[1].strip() if len(parts) > 1 else ""
            
            # 6. Route to Native Drafts (Asynchronous Workflow)
            try:
                result = drafts.create_draft(service, sender_email, to_email, subject, body, thread_id=thread_id, message_id=message_id)
                if result:
                    print(f"✅ Draft successfully prepared for {to_email}. Ready for your review and transmission from your mobile Gmail app.")
                    save_proof("CREATE_DRAFT_FROM_SEND", f"Drafted for {to_email}. Subject: {subject}. Thread ID: {thread_id}")
            except Exception as e:
                logging.error(f"Error creating draft: {e}")
                print("Gmail connection failed\nPlease check your credentials\nCheck logs for details")

        elif action == "DELETE":
            sender_email = params.get("sender", "")
            is_spam = params.get("spam", False)
            
            if sender_email:
                count_ids = deleter.get_emails_count_for_deletion(service, f"from:{sender_email}")
                if count_ids and ask_approval(f"I found {len(count_ids)} emails from {sender_email}. Shall I delete them ALL?"):
                    deleted = deleter.delete_all_from_sender(service, sender_email)
                    print(f"Done. {deleted} emails deleted.")
                    save_proof("DELETE_EMAILS", f"Deleted {deleted} emails from {sender_email}")
                elif not count_ids:
                    print(f"No emails found from {sender_email}.")
            elif is_spam:
                count_ids = deleter.get_emails_count_for_deletion(service, "in:spam")
                if count_ids and ask_approval(f"I found {len(count_ids)} emails in spam. Shall I delete them ALL?"):
                    deleted = deleter.delete_all_spam(service)
                    print(f"Done. {deleted} spam emails deleted.")
                    save_proof("DELETE_SPAM", f"Deleted {deleted} spam emails")
                elif not count_ids:
                    print("No spam emails found.")
            else:
                print("Please specify what to delete (e.g. from a sender or spam).")

        elif action == "LABEL":
            label_name = params.get("label_name", "")
            sender_email = params.get("sender", "")
            
            if label_name:
                # Need to find if label exists or create it
                all_labels = labels.list_labels(service)
                label_id = None
                for l in all_labels:
                    if l['name'].lower() == label_name.lower():
                        label_id = l['id']
                        break
                
                if not label_id:
                    print(f"Creating new label: {label_name}")
                    new_label = labels.create_label(service, label_name)
                    if new_label:
                        label_id = new_label['id']
                        
                if sender_email and label_id:
                    print(f"Attaching label {label_name} to all emails from {sender_email}...")
                    ids_to_label = deleter.get_emails_count_for_deletion(service, f"from:{sender_email}")
                    if ids_to_label:
                        labels.attach_label_to_emails(service, ids_to_label, label_id)
                        print(f"Done. Label {label_name} created and attached to {len(ids_to_label)} emails.")
                        save_proof("LABEL_EMAILS", f"Created/Found {label_name}. Attached to {len(ids_to_label)} emails from {sender_email}.")
                    else:
                        print(f"No emails found from {sender_email} to label.")
                else:
                    save_proof("CREATE_LABEL", f"Created label {label_name}")
            else:
                print("Label name is required.")

        elif action == "SEARCH":
            keyword = params.get("keyword", "")
            sender_email = params.get("sender", "")
            date_query = params.get("date", "")
            
            results = search.search_emails(service, sender=sender_email, keyword=keyword, date=date_query)
            print(f"Found {len(results)} matching emails.")
            for res in results:
                print(f"- {res['snippet']}")
                
            save_proof("SEARCH_EMAILS", f"Searched with params {params}. Found {len(results)}.")

        elif action == "DRAFT":
            to_email = params.get("to", "")
            subject = params.get("subject", "No Subject")
            body_instructions = params.get("body", "")
            draft_id = params.get("draft_id", "")
            
            if draft_id:
                # User wants to send an existing draft
                if ask_approval(f"Send draft {draft_id}?"):
                    drafts.send_draft(service, draft_id)
                    print("Draft sent.")
                    save_proof("SEND_DRAFT", f"Sent draft {draft_id}")
            elif to_email:
                # Create a new draft
                print("Drafting email with Ollama...")
                my_profile = memory_sys.get_profile()
                sender_email = my_profile.get("email", "me@example.com")

                # Fetch Contextual History and Threading IDs
                context_history = ""
                thread_id = None
                message_id = None
                
                print(f"Fetching recent context for {to_email}...")
                ctx = reader.get_latest_context_for_contact(service, to_email)
                if ctx:
                    context_history = f"SUBJECT: {ctx['Subject']}\nDATE: {ctx['Date']}\nCONTENT: {ctx['Body']}"
                    thread_id = ctx.get('thread_id')
                    message_id = ctx.get('message_id')
                    print(f"Context found. Threading enabled (Thread ID: {thread_id})")

                # Generate content with history
                body = write_email_content(body_instructions, "DRAFT", "Recipient", "", my_profile, context_history)
                
                draft = drafts.create_draft(service, sender_email, to_email, subject, body, thread_id=thread_id, message_id=message_id)
                if draft:
                    print("Draft saved.")
                    save_proof("CREATE_DRAFT", f"Draft saved for {to_email}. Subject: {subject}")
            else:
                # Just list drafts
                draft_list = drafts.list_drafts(service)
                print(f"You have {len(draft_list)} drafts.")
                save_proof("LIST_DRAFTS", f"Listed {len(draft_list)} drafts.")

        elif action == "SUMMARIZE":
            print("Fetching unread emails for Priority Digest...")
            unread_emails = reader.read_unread_emails(service, max_results=15)
            
            if unread_emails:
                print(f"Synthesizing briefing for {len(unread_emails)} emails...")
                from agent.brain import generate_executive_digest
                digest = generate_executive_digest(unread_emails)
                
                my_profile = memory_sys.get_profile()
                my_email = my_profile.get("email", "me@example.com")
                subject = f"Executive Priority Digest - {datetime.date.today().strftime('%Y-%m-%d')}"
                
                result = drafts.create_draft(service, my_email, my_email, subject, digest)
                if result:
                    print(f"✅ Priority Digest successfully prepared. Ready for your review in your drafts.")
                    save_proof("EXECUTIVE_DIGEST", f"Generated digest for {len(unread_emails)} emails and saved as draft.")
            else:
                print("No unread emails found to summarize.")

        elif action == "MEMORY":
            mem_type = params.get("type", "contact")
            name = params.get("name", "")
            value = params.get("value", "")
            
            if name and value:
                if mem_type == "contact":
                    memory_sys.add_contact(name, value)
                elif mem_type == "template":
                    memory_sys.add_template(name, value)
                elif mem_type == "recurring":
                    memory_sys.add_recurring_task(name, value)
                else:
                    memory_sys.add_contact(name, value)
                    
                print(f"Saved. I will remember {name}.")
                save_proof("SAVE_MEMORY", f"Saved {mem_type}: {name} -> {value}")
            else:
                print("Not enough information to save to memory.")

        else:
            print(f"Action {action} is not fully implemented yet or I didn't understand.")
            
    except Exception as e:
        logging.error(f"Gmail API failed during {action}: {e}")
        print("Gmail connection failed\nPlease check your credentials\nCheck logs for details")
