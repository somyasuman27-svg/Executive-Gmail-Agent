## gmail_agent/main.py

`python
import sys
import logging
from gmail.auth import authenticate_gmail
from memory.memory import MemorySystem
from agent.brain import understand_intent
from agent.planner import execute_plan
from agent.daemon import start_daemon

COMMANDS = {
    "SEND": ["write email", "send email", "compose email", "new email"],
    "READ": ["read emails", "show emails", "check inbox", "read inbox", "show unread", "check mail"],
    "LABEL": ["create label", "add label", "manage labels", "show labels", "list labels"],
    "SEARCH": ["search emails", "find emails", "look for email", "search inbox"],
    "DRAFT": ["save draft", "create draft", "show drafts", "list drafts", "send draft"],
    "DELETE": ["delete email", "remove email", "delete spam", "clean inbox"],
    "MEMORY": ["remember", "save contact", "update profile", "show memory"],
    "HELP": ["help", "commands", "what can you do"]
}

def recognize_command(user_input):
    ui_lower = user_input.lower().strip()
    ui_words = set(ui_lower.split())

    for action, aliases in COMMANDS.items():
        if ui_lower in aliases:
            return action

    suggestions = set()
    for action, aliases in COMMANDS.items():
        for alias in aliases:
            alias_words = set(alias.split())
            # fuzzy matching: check if any substantial word matches
            if ui_words & alias_words:
                suggestions.add(action)

    if suggestions:
        print(f"Did you mean one of these actions? {', '.join(sorted(list(suggestions))[:3])}")
    else:
        print("Did you mean one of these actions? READ, SEND, HELP")
    return None

# Configure basic logging to catch errors without crashing
logging.basicConfig(filename='agent_errors.log', level=logging.ERROR, 
                    format='%(asctime)s - %(levelname)s - %(message)s')

def print_welcome():
    """Show the starting screen to the user."""
    print("=" * 50)
    print("🤖 GMAIL AI AGENT (Ollama powered)")
    print("=" * 50)
    print("Type your command in plain English.")
    print("Type 'exit' or 'quit' to close the agent.")
    print("-" * 50)

def main():
    """Main loop for the Gmail AI Agent."""
    print("Starting up the agent...")
    
    # 1. Load memory
    memory_sys = MemorySystem()
    print("Memory loaded.")
    
    # Check profile
    profile = memory_sys.get_profile()
    if not profile or not profile.get("name"):
        print("Welcome! Let me set up your profile.")
        name = input("Your full name: ")
        position = input("Your job position: ")
        company = input("Your company: ")
        email = input("Your email address: ")
        phone = input("Your phone number: ")
        memory_sys.save_profile({
            "name": name,
            "position": position,
            "company": company,
            "email": email,
            "phone": phone
        })
        print(f"Profile saved. Welcome, {name}!")
    
    # 2. Authenticate Gmail
    service = authenticate_gmail()
    if not service:
        print("Failed to authenticate with Gmail. Please check your credentials.json and run again.")
        sys.exit(1)
    print("Gmail authenticated successfully.")
    
    # 3. Start background daemon
    start_daemon()
    
    print_welcome()
    
    # 4. Main conversation loop
    while True:
        try:
            user_input = input("\nYou: ").strip()
            
            if user_input.lower() in ['exit', 'quit']:
                print("Goodbye!")
                break
                
            if not user_input:
                continue
                
            action = recognize_command(user_input)
            if action == "HELP":
                print("Available commands:")
                for cat, aliases in COMMANDS.items():
                    print(f"- {cat}: {', '.join(aliases)}")
                continue
                
            if action:
                # Bypass understand_intent for these strict commands
                intent_dict = {"action": action, "parameters": {}}
                execute_plan(service, memory_sys, intent_dict)
            else:
                print("I did not understand that command.")
                print("Type 'help' to see all commands.")
            
        except KeyboardInterrupt:
            print("\nGoodbye!")
            break
        except Exception as e:
            # Never crash completely
            logging.error(f"Unexpected error in main loop: {e}")
            print("\nOops! Something went wrong. Check agent_errors.log. Let's try another command.")

if __name__ == "__main__":
    main()
`

## gmail_agent/agent/brain.py

`python
import json
import logging
import time

try:
    import ollama
except ImportError:
    logging.warning("ollama package not installed. Run: pip install ollama")

def _call_ollama_with_retry(messages, model="qwen3:latest", retries=3, timeout=30):
    """Helper to call Ollama with retry logic and timeout handling."""
    for attempt in range(retries):
        try:
            # We use httpx inside ollama which supports options but currently
            # Ollama's Python client doesn't explicitly expose timeout, so we just
            # rely on its internal connection handling or we can try using the 'options'
            response = ollama.chat(
                model=model,
                think=False,
                messages=messages
            )
            return response
        except Exception as e:
            logging.error(f"Ollama call failed on attempt {attempt + 1}/{retries}: {e}")
            if attempt < retries - 1:
                time.sleep(2)
            else:
                logging.error("All Ollama retries failed.")
                raise e

def understand_intent(user_input, memory_context=""):
    """
    Send the user's command to Ollama (qwen3:latest) to understand what they want.
    Returns a structured JSON dictionary containing the action and parameters.
    """
    
    system_prompt = f"""You are the Brain of a Gmail AI Agent. 
Your ONLY job is to convert the user's natural language command into a strict JSON dictionary.
Do NOT output any conversational text. ONLY output valid JSON.

Here is the user's saved memory for context:
{json.dumps(memory_context, indent=2) if memory_context else "{}"}

Valid Actions:
READ - reading or listing emails (needs 'unread_only' bool, 'sender', 'subject' if specified)
SEND - sending a new email (needs 'recipient_name', 'topic', 'email_type' [CORPORATE, FRIENDLY, CELEBRATION, DOCUMENT, FOLLOW_UP])
DELETE - deleting emails (needs 'sender', 'spam' bool)
LABEL - creating or attaching labels (needs 'label_name', 'sender' to attach to)
SEARCH - searching for emails (needs 'keyword', 'sender', 'date')
DRAFT - saving or sending drafts (needs 'to', 'subject', 'body' or 'draft_id')
SUMMARIZE - summarizing an email (needs 'email_id' if known)
MEMORY - saving something to memory (needs 'name', 'value', 'type' [contact, template, recurring])

Format to return EXACTLY:
{{
  "action": "ACTION_NAME",
  "parameters": {{
     "param1": "value1"
  }}
}}
"""

    messages = [
        {"role": "system", "content": system_prompt},
        {"role": "user", "content": user_input}
    ]

    try:
        response = _call_ollama_with_retry(messages)
        result_text = response.message.content.strip()
        
        # Cleanup JSON formatting
        if result_text.startswith("```json"):
            result_text = result_text[7:]
        if result_text.startswith("```"):
            result_text = result_text[3:]
        if result_text.endswith("```"):
            result_text = result_text[:-3]
            
        result_dict = json.loads(result_text.strip())
        return result_dict
        
    except json.JSONDecodeError as e:
        logging.error(f"Failed to parse Ollama JSON: {e}")
        return None
    except Exception as e:
        logging.error(f"Error calling Ollama: {e}")
        return None

def write_email_content(topic, email_type, recipient_name, recipient_relation, sender_profile):
    """
    Use Ollama to draft the actual body of an email based on user instructions and profile context.
    """
    system_prompt = f"""You are an expert professional email writer. Write ONLY the email Subject and Body.
Do not include any introductory or explanatory text.
Use the following format EXACTLY:
Subject: [Your Subject Here]

[Your Body Here]

CONTEXT:
- Email Type/Style: {email_type}
- Recipient Name: {recipient_name}
- Recipient Relation to sender: {recipient_relation}
- Topic: {topic}
- Sender Profile: {json.dumps(sender_profile)}

STYLE RULES:
- CORPORATE: Professional tone, formal greeting, proper structure, full signature with position.
- FRIENDLY: Casual tone, friendly greeting, relaxed language, just name in signature.
- CELEBRATION: Warm and cheerful tone, celebratory language, just personal name in signature.
- DOCUMENT: Brief and clear, mention what is attached and why, professional but concise.
- FOLLOW UP: Polite, reference previous communication, clear call to action.

Make sure to append the correct signature at the end based on the style rules and sender profile.
"""
    messages = [
        {"role": "system", "content": system_prompt},
        {"role": "user", "content": "Please write the email now."}
    ]
    try:
        response = _call_ollama_with_retry(messages)
        return response.message.content.strip()
    except Exception as e:
        logging.error(f"Error generating email content with Ollama: {e}")
        return "Error generating content."

def rewrite_email_content(current_draft, feedback):
    """
    Rewrite the email based on user feedback.
    """
    system_prompt = "You are an expert professional email writer. Rewrite the provided email draft according to the user's feedback. Write ONLY the updated Subject and Body. Do not include any introductory text."
    user_prompt = f"Here is the current draft:\n\n{current_draft}\n\nUser feedback/changes requested: {feedback}\n\nPlease rewrite it."
    messages = [
        {"role": "system", "content": system_prompt},
        {"role": "user", "content": user_prompt}
    ]
    try:
        response = _call_ollama_with_retry(messages)
        return response.message.content.strip()
    except Exception as e:
        logging.error(f"Error rewriting email content with Ollama: {e}")
        return "Error generating content."
`

## gmail_agent/agent/planner.py

`python
import json
import logging
from agent.brain import write_email_content, rewrite_email_content
from gmail import reader, sender, labels, filters, search, drafts, deleter
from memory.memory import MemorySystem
from utils.proof import save_proof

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

            # Get sender profile context without interrogation
            my_profile = memory_sys.get_profile()
            sender_email = my_profile.get("email", "me@example.com")
            if not my_profile.get("name"): my_profile["name"] = "User"
            
            # 4. Drafting email with Ollama (Let LLM organically decide tone)
            print("\nDrafting email with Ollama...")
            draft_content = write_email_content(topic, email_type, recipient_name, recipient_relation, my_profile)
            
            while True:
                print("\n--- EMAIL PREVIEW ---")
                print(f"To: {to_email}")
                print(f"{draft_content}")
                print("---------------------\n")
                
                feedback = input("Send this email? yes or no: ").strip()
                if feedback.lower() in ['yes', 'y']:
                    break
                else:
                    change_req = input("What to change? ").strip()
                    print("\nRewriting email based on your feedback...")
                    draft_content = rewrite_email_content(draft_content, change_req)
            
            subject = "No Subject"
            body = draft_content
            if draft_content.startswith("Subject:"):
                parts = draft_content.split('\n', 1)
                subject = parts[0].replace("Subject:", "").strip()
                body = parts[1].strip() if len(parts) > 1 else ""
            
            try:
                result = sender.send_email(service, sender_email, to_email, subject, body)
                if result:
                    print("Email sent successfully")
                    save_proof("SEND_EMAIL", f"Sent to {to_email}. Subject: {subject}. ID: {result.get('id')}")
            except Exception as e:
                logging.error(f"Error sending email: {e}")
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
                sender_email = my_profile.get("email", "me@example.com")
                draft = drafts.create_draft(service, sender_email, to_email, subject, final_body)
                if draft:
                    print("Draft saved.")
                    save_proof("CREATE_DRAFT", f"Draft saved for {to_email}. Subject: {subject}")
            else:
                # Just list drafts
                draft_list = drafts.list_drafts(service)
                print(f"You have {len(draft_list)} drafts.")
                save_proof("LIST_DRAFTS", f"Listed {len(draft_list)} drafts.")

        elif action == "SUMMARIZE":
            email_id = params.get("email_id", "")
            if email_id:
                print(f"Sorry, summarizing specific email {email_id} is not fully implemented yet.")
            else:
                print("I need an email ID to summarize. Try reading emails first.")
            save_proof("SUMMARIZE", f"Attempted to summarize {email_id}")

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
`

