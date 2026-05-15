# Chapter 2: The AI Brain (`agent/brain.py` & `agent/planner.py`)

Now we move into the "Brain" of the operation. This code lives in the `agent/` folder and is responsible for talking to the AI (Ollama) and deciding the step-by-step actions.

## 1. `agent/brain.py` (The Thinker)
This file is dedicated exclusively to communicating with the Artificial Intelligence model (`qwen3:latest`).

### Block 1: Setup and Safety Checks
```python
import json
import logging
import time

try:
    import ollama
except ImportError:
    logging.warning("ollama package not installed. Run: pip install ollama")
```
- **What it does:** It tries to import the `ollama` library. 
- **Why we need it:** If the user forgot to install `ollama`, instead of the program immediately crashing with a confusing error, it gives a friendly warning: "Run pip install ollama".

### Block 2: The Retry Helper (A Huge Bug Fix!)
```python
def _call_ollama_with_retry(messages, model="qwen3:latest", retries=3, timeout=30):
    for attempt in range(retries):
        try:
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
```
- **What it does:** This is a "wrapper". Whenever we want to talk to the AI, we use this function. If the AI doesn't respond (maybe your computer is slow or the server disconnected), it waits 2 seconds (`time.sleep(2)`) and tries again, up to 3 times.
- **The Issue Before (Feature History):** In an older version, we used the Google Gemini AI instead of Ollama. The retry logic in `gemini_handler.py` had a bug where it accidentally caused an infinite loop (recursion), freezing the whole program! This was fixed during the "Fixing Gemini API Retry Logic" session by removing the recursion and using a simple `for loop` instead. This safe, loop-based retry logic was carried over when we migrated to Ollama!

### Block 3: Structuring the Brain's Output
```python
def understand_intent(user_input, memory_context=""):
    system_prompt = f"""You are the Brain of a Gmail AI Agent. 
Your ONLY job is to convert the user's natural language command into a strict JSON dictionary.
Do NOT output any conversational text. ONLY output valid JSON.
...
Format to return EXACTLY:
{{
  "action": "ACTION_NAME",
  "parameters": {{ "param1": "value1" }}
}}
"""
```
- **What it does:** This provides the "System Prompt" to the AI. It tells the AI *who* it is and *how* it must respond.
- **Why it matters:** AI loves to chat. If you ask it to do something, it might say "Sure! I can help with that. Here is your data..." But Python code cannot read English chatter; it needs strict data structures (JSON). This prompt forces the AI to reply *only* in computer code.

### Block 4: Cleaning the AI's Output
```python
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
```
- **What it does:** Even when told not to, the AI sometimes wraps its JSON in markdown formatting like ```json ... ```. This block manually slices those backticks off before Python tries to read it (`json.loads()`).
- **Who uses it:** This prevents crashes if the AI gets a little too creative with its formatting.

### Block 5: Writing the Email
```python
def write_email_content(topic, email_type, recipient_name, recipient_relation, sender_profile):
    system_prompt = f"""You are an expert professional email writer. Write ONLY the email Subject and Body...
CONTEXT:
- Email Type/Style: {email_type}
- Sender Profile: {json.dumps(sender_profile)}

STYLE RULES:
- CORPORATE: Professional tone, formal greeting...
- FRIENDLY: Casual tone...
- CELEBRATION: Warm and cheerful...
"""
```
- **What it does:** When you want to send an email, this function generates the text. It passes in rules for different "tones" (Corporate, Friendly, Celebration).
- **The Issue Before (Feature History):** Originally, the system didn't know *how* you wanted to sound. The "Automated Gmail Agent Overhaul" added strict style rules and parameters, making the generated emails much more accurate and human-like!

---

## 2. `agent/planner.py` (The Step-by-Step Executor)
If `brain.py` is the Thinker, `planner.py` is the Doer. It takes the JSON dictionary from the Brain and actually triggers the Gmail functions.

### Block 6: Safety Approval
```python
def ask_approval(message):
    """Ask the user for yes/no approval before doing risky actions."""
    print(f"\n⚠️  {message}")
    answer = input("Shall I proceed? (yes/no): ").strip().lower()
    return answer in ['yes', 'y']
```
- **What it does:** A very simple function that asks for your permission.
- **When is it used:** If you ask the AI to delete emails or send a draft, the Planner will call this function to make sure you *actually* want to do it before destroying your data!

### Block 7: Executing the Action
```python
def execute_plan(service, memory_sys, intent_dict):
    action = intent_dict.get("action", "").upper()
    params = intent_dict.get("parameters", {})

    print(f"\n[Agent Planner] Recognized Action: {action}")
```
- **What it does:** It looks at the dictionary created by `main.py` (e.g., `{"action": "READ"}`) and extracts the action word.

### Block 8: The Reading Branch
```python
        if action == "READ":
            sender_email = params.get("sender", "")
            unread = params.get("unread_only", False)
            
            if unread:
                emails = reader.read_unread_emails(service)
            elif sender_email:
                emails = reader.read_from_sender(service, sender_email)
            else:
                emails = reader.read_inbox(service)
                
            save_proof("READ_EMAILS", f"Read {len(emails)} emails. Params: {params}")
```
- **What it does:** It acts like a giant railway switch. If the action is `READ`, it checks if you want unread emails, or emails from a specific sender. Then it calls the `reader.py` file to actually get them from Google.
- **What is `save_proof`?**: Notice how at the end, it calls `save_proof()`. This is part of the "Proof of Action" logging system. It creates a physical record that the AI read your emails, so you can track its activity later.

### Block 9: The Interactive Drafting Branch
```python
        elif action == "SEND":
            # ... (code asks for name and topic)
            print("\nDrafting email with Ollama...")
            draft_content = write_email_content(topic, email_type, recipient_name, "", my_profile)
            
            while True:
                print(f"{draft_content}")
                feedback = input("Send this email? yes or no: ").strip()
                if feedback.lower() in ['yes', 'y']:
                    break
                else:
                    change_req = input("What to change? ").strip()
                    draft_content = rewrite_email_content(draft_content, change_req)
```
- **What it does:** This is the interactive email drafter. After the AI writes the email, it prints it to the screen and asks if it's okay. If you say "no", it asks what to change, and sends your feedback back to `rewrite_email_content()` in the brain. It loops this until you are happy!

### Block 10: The Deletion Branch
```python
        elif action == "DELETE":
            sender_email = params.get("sender", "")
            if sender_email:
                count_ids = deleter.get_emails_count_for_deletion(service, f"from:{sender_email}")
                if count_ids and ask_approval(f"I found {len(count_ids)} emails from {sender_email}. Shall I delete them ALL?"):
                    deleter.delete_all_from_sender(service, sender_email)
```
- **What it does:** The most dangerous command! It counts how many emails you are about to delete. Notice how it uses `ask_approval()` right before pulling the trigger. This is a critical safety feature for any AI tool interacting with user data.
