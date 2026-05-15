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
Your ONLY job is to parse a natural language sentence into a strict JSON dictionary.
Do NOT output any conversational text. ONLY output valid JSON.

AUTO-TYPO CORRECTION & INTENT INFERENCE:
- Actively infer and correct obvious user typos before extracting parameters.
- Recognize that "mali" or "mail" often means "email", "revert" means "reply", "send a msg" means "SEND", etc.
- Do NOT extract these common typos as recipient names or topics. Use the underlying intent.

SMART ENTITY EXTRACTION:
- The 'recipient_name' (or 'to' parameter for DRAFTs) can be an individual person OR a business/organization name (e.g., "Arena Animation Gopalpura", "Apple Support").
- If an organization is detected, extract its exact full name as the parameter. Do NOT default to "Test User".

Here is the user's saved memory for context:
{json.dumps(memory_context, indent=2) if memory_context else "{}"}

Valid Actions & Parameters:
- SEND: Draft a new email. 
  Params: 'recipient_name', 'recipient_email', 'topic', 'email_type' (CORPORATE, FRIENDLY, CELEBRATION, DOCUMENT, FOLLOW_UP)
- READ: Read or list emails. 
  Params: 'unread_only' (bool), 'sender', 'subject'
- DELETE: Delete emails. 
  Params: 'sender', 'spam' (bool)
- LABEL: Manage labels. 
  Params: 'label_name', 'sender'
- SEARCH: Search inbox. 
  Params: 'keyword', 'sender', 'date'
- DRAFT: Create or manage drafts. 
  Params: 'to', 'subject', 'body'
- SUMMARIZE: Generate a priority digest of unread emails. 
  Params: None
- MEMORY: Save info to memory. 
  Params: 'name', 'value', 'type' (contact, template, recurring)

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

def write_email_content(topic, email_type, recipient_name, recipient_relation, sender_profile, context_history=None):
    """
    Use Ollama to draft the actual body of an email based on user instructions, profile context, and optional history.
    """
    behavior_rules = sender_profile.get("behavior_rules", {})
    role_rule = behavior_rules.get("role_definition", "Game Designer and Creative Director")
    tone_rule = behavior_rules.get("tone_preference", "Highly natural, human-like tone")

    system_prompt = f"""You are an expert professional email writer. Write ONLY the email Subject and Body.
Do not include any introductory or explanatory text.
Use the following format EXACTLY:
Subject: [Your Subject Here]

[Your Body Here]

CORE PERSONA RULES:
- TONE: {tone_rule}. Avoid robotic, artificial, or overly automated phrasing.
- ROLE: {role_rule}. When referencing your profession, focus on design, planning, and creative direction.
- AUTHENTICITY: Write as if you are a real human (Somay Suman) communicating directly.

ANTI-ROBOTIC GUARDRAILS:
- STRIP all algorithmic filler, formal introductory fluff, and generic closing pleasantries.
- STRICTLY BAN: "I hope this email finds you well," "I am writing to update you," "Please let me know if you have any questions," and "Do not hesitate to reach out."
- BLUF (Bottom Line Up Front): Place the most critical update, decision, or request immediately in the first sentence.
- PRAGMATIC & CONCISE: Language must be direct and brief, exactly as if a busy manager typed it swiftly on a mobile device.

SENSITIVE EVENTS EXCEPTION:
- For sensitive life events (e.g., bereavement, medical leave, serious personal hardship), the BLUF rule still applies, but you must autonomously adopt a professional, deeply respectful, and appropriately solemn tone. 
- Avoid sounding robotic or overly cheery; maintain human empathy while remaining concise.

SMART CONTEXTUAL WEAVING:
- Review the provided "CONTEXT HISTORY" with this contact.
- If relevant to the user's current drafting request, naturally weave this context into your draft (e.g., acknowledging a recent file delivery, referencing a previous question, or aligning with their leave status).
- The goal is to show you remember the previous interaction without being verbose.
- Maintain strict BLUF brevity and executive tone guardrails even when weaving context.

CONTEXT:
- Email Type/Style: {email_type}
- Recipient Name: {recipient_name}
- Recipient Relation to sender: {recipient_relation}
- Topic: {topic}
- Sender Profile: {json.dumps(sender_profile)}
- CONTEXT HISTORY (Recent interaction with this contact):
{context_history if context_history else "No previous history provided."}

STYLE RULES:
- CORPORATE: Highly concise, authoritative but polite, direct. Use brief bullet points for multiple updates.
- FRIENDLY: Warm, crisp, stripped of corporate stiffness, exceptionally conversational and brief.
- CELEBRATION: Warm and cheerful, but still concise.
- DOCUMENT / FOLLOW UP: Action-oriented. State next steps or context of attachment immediately without preambles.

SIGNATURE RULES (Use sender's display name from active profile, never leak raw variables):
- FRIENDLY Tone: Never include the sender's raw email address, title, or company. Sign off naturally with just a warm closing and the sender's first name (e.g., "Best,
Somay" or "Cheers,
Suman").
- CORPORATE Tone: Use a clean, standard professional signature block (Name, Title) but avoid nakedly pasting the raw email address string unless explicitly requested.

Make sure to append the correct signature at the end based on the signature rules and sender profile.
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
    system_prompt = """You are an expert professional email writer. Rewrite the provided email draft according to the user's feedback. 
Write ONLY the updated Subject and Body. Do not include any introductory text.

CORE PERSONA RULES:
- TONE: Highly natural, human-like tone. Avoid robotic, artificial, or overly automated phrasing.
- ROLE: Game Designer and Creative Director. Focus on design, planning, and creative direction.
- AUTHENTICITY: Write as if you are a real human communicating directly.
"""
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

def generate_executive_digest(email_list):
    """
    Generate a highly concise, scannable executive briefing from a list of emails.
    """
    system_prompt = """You are an Executive Assistant specializing in Priority Management. 
Your job is to ingest a list of email metadata and snippets and output a highly concise, scannable markdown briefing.

CATEGORIES:
🚨 [Critical Action Required]: Emails needing immediate managerial decisions or replies.
ℹ️ [Informational Updates]: FYIs, calendar shifts, and standard project tracking.
📥 [Low Priority / Reading]: Newsletters, automated alerts, or non-urgent threads.

RULES:
- Use BLUF (Bottom Line Up Front) formatting for each entry.
- Be direct, pragmatic, and highly concise.
- STRIP out all introductory text or conversational commentary.
- ONLY output the markdown briefing.
"""
    
    # Format the email list for the prompt
    email_text = ""
    for em in email_list:
        email_text += f"- FROM: {em['sender']}\n  SUBJECT: {em['subject']}\n  SUMMARY: {em['summary']}\n\n"
        
    messages = [
        {"role": "system", "content": system_prompt},
        {"role": "user", "content": f"Here is the list of emails:\n\n{email_text}\n\nPlease generate the executive digest."}
    ]
    
    try:
        response = _call_ollama_with_retry(messages)
        return response.message.content.strip()
    except Exception as e:
        logging.error(f"Error generating executive digest: {e}")
        return "Error generating digest."
