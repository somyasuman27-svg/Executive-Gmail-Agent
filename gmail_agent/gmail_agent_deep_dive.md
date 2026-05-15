# Introduction to the Gmail AI Agent
## A Beginner's Guide to Building Your Own AI Assistant

Welcome! This guide will teach you, step-by-step, how the **Gmail AI Agent** works. By the end of this document, you'll understand how a Python program can use Artificial Intelligence (AI) to read, write, and manage your emails automatically!

---

## 1. What is the Gmail AI Agent?
The Gmail AI Agent is a "smart assistant" that runs on your computer. It connects to your Gmail account using the **Gmail API** (a way for programs to talk to Gmail) and uses an AI model called **Ollama (Qwen3)** to understand your instructions and write emails for you.

Imagine having a secretary who reads your mind (through text commands), drafts emails, saves them, and even cleans up your inbox. That's what this project does!

---

## 2. Project Structure: How is it Organized?
When building a large project, developers split the code into different folders to keep things organized. Here is the structure of our project:

```text
gmail_agent/
│
├── main.py                <-- The starting point (Entry file)
├── .env                   <-- Secret settings (like passwords)
├── requirements.txt       <-- List of installed Python libraries
│
├── agent/                 <-- The AI Brain
│   ├── brain.py
│   └── planner.py
│
├── gmail/                 <-- The Hands (Connects to Gmail)
│   ├── auth.py
│   ├── reader.py
│   ├── sender.py
│   └── ...
│
├── memory/                <-- The Notebook
│   └── memory.py
│
└── utils/                 <-- Helpful Tools
    └── proof.py
```

Let's dive into each part!

---

## 3. The Entry Point: `main.py`
Think of `main.py` as the **Manager** of the project. When you run the program, this is the file that gets executed first. 

**What it does:**
- It wakes up the AI (`brain.py`).
- It connects to your Gmail (`auth.py`).
- It asks you: *"What do you want to do today?"*
- It listens to your commands (e.g., "Draft an email to John saying hello") and passes them to the AI to figure out the next steps.

---

## 4. The AI Brain: `agent/` Folder
This folder contains the actual "intelligence" of the assistant.

### `brain.py`
This script talks to **Ollama**, which is the AI engine running locally on your computer. When you give a command, `brain.py` sends that text to the AI model (`Qwen3`). The AI reads your command and decides if it needs to read an email, draft an email, or search for something.

### `planner.py`
Once the AI knows *what* to do, `planner.py` creates a **Step-by-Step Plan**. For example, if you say "Reply to the last email from Mom," the planner creates these steps:
1. Search for the last email from Mom.
2. Read the email content.
3. Draft a reply using the AI.
4. Save the reply as a draft in Gmail.

---

## 5. The Hands: `gmail/` Folder
The AI can think, but it can't actually touch your Gmail without these tools. This folder contains code that directly interacts with Google's servers.

- **`auth.py`**: This is the security guard. It logs into your Gmail account safely using a `credentials.json` file. It asks for your permission the first time it runs.
- **`reader.py`**: This script opens emails and reads the text inside them.
- **`sender.py`**: This script takes an email draft and clicks the "Send" button.
- **`drafts.py`**: This saves an email so you can review it later before sending.
- **`filters.py` & `labels.py`**: These organize your inbox by moving emails to specific folders (like "Work" or "Spam").
- **`search.py`**: This uses Gmail's search bar to find specific emails.
- **`deleter.py`**: This moves emails to the trash.

---

## 6. The Notebook: `memory/memory.py`
Just like humans, AI needs to remember things. `memory.py` is the assistant's notepad.
- **Short-term Memory**: It remembers what you talked about a few minutes ago. (e.g., "Send an email to John." ... "Actually, make it to Sarah instead.")
- **Long-term Memory**: It saves important facts for the future.

---

## 7. Helpful Tools: `utils/proof.py`
When an AI does something automatically, you want to make sure it actually did it! `proof.py` takes notes of every action. If it sends an email, it creates a log saying: *"Sent email to Sarah at 2:00 PM."* This is called **Proof of Action**, ensuring the AI doesn't do things secretly behind your back.

---

## 8. Testing: `test_suite.py`
Before giving an AI the power to send emails, developers write tests to make sure it won't send an angry email to the boss by mistake! 
`test_suite.py` and `test_email_flow.py` are fake scenarios. They pretend to give the AI commands and check if the AI does exactly what it's supposed to do. If the AI passes the test, it's ready to use!

---

## Summary
You just learned the architecture of a real-world AI application! 
1. **`main.py`** gets your command.
2. **`brain.py`** and **`planner.py`** figure out what to do.
3. **`gmail/`** executes the actions on your inbox.
4. **`memory.py`** remembers the context.
5. **`proof.py`** logs what happened.

Keep practicing, and soon you'll be writing your own AI agents!


---

# Chapter 1: The Core Architecture and Entry Point (`main.py`)

Welcome to the Deep Dive of the Gmail AI Agent! In this guide, we are going to look at the actual code that runs this assistant. We will go through it block by block, explaining the "Why, Who, What, When, and Where" for every piece, so even if you are completely new to programming, you will understand how it works!

## The Project Structure Refresher
Before we look at the code, remember that the agent is split into different jobs:
1. `main.py` is the **Entry Point** (The Manager).
2. `agent/` handles the **AI Brain**.
3. `gmail/` handles the **Gmail API** (The Hands).
4. `memory/` handles **Remembering things**.

Let's dive into the first file that gets executed when you run the program: `main.py`.

---

## `main.py` - The Manager
When you type `python main.py` in your terminal, this is the file that Python reads first.

### Block 1: The Imports
```python
import sys
import logging
from gmail.auth import authenticate_gmail
from memory.memory import MemorySystem
from agent.brain import understand_intent
from agent.planner import execute_plan
```
- **What it does:** This brings in tools from other files so `main.py` can use them.
- **Why we need it:** Instead of putting 1,000 lines of code in one file, we split it up. `main.py` needs the `auth` (to log in), `MemorySystem` (to remember), and `brain/planner` (to think and act).
- **Who uses it:** Python reads this first so the Manager knows where its "workers" are located.

### Block 2: The Command Dictionary
```python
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
```
- **What it does:** This is a dictionary that maps an Action (like `SEND`) to a list of phrases the user might type (like "write email" or "compose email").
- **Why we need it:** Originally, the project sent *everything* you typed directly to the AI to figure out what you meant. But sometimes the AI made mistakes! To fix this (part of the "Automated Gmail Agent Overhaul"), we created strict commands. Now, the system instantly knows what you want to do without having to ask the AI.
- **Where it's used:** In the next block, the fuzzy matching function looks at this list.

### Block 3: Recognizing the Command
```python
def recognize_command(user_input):
    ui_lower = user_input.lower().strip()
    
    for action, aliases in COMMANDS.items():
        if ui_lower in aliases:
            return action
```
- **What it does:** This function takes what you typed (`user_input`), makes it all lowercase (`ui_lower`), and checks if it perfectly matches any of the phrases in the `COMMANDS` list.
- **When it runs:** Immediately after you hit Enter on your keyboard.
- **Features:** It uses `.strip()` to remove accidental spaces if you typed "send email ".

### Block 4: Fuzzy Suggestions
```python
    suggestions = []
    for action, aliases in COMMANDS.items():
        for alias in aliases:
            # simple substring matching for fuzzy suggestions
            if len(ui_lower) > 3 and (ui_lower in alias or alias in ui_lower):
                suggestions.append(alias)
                
    if suggestions:
        print(f"Did you mean one of these? {', '.join(suggestions[:3])}")
    else:
        print("Did you mean one of these? write email, read emails, help")
    return None
```
- **What it does:** If you made a typo (e.g., you typed "read emils"), it doesn't just crash. It looks to see if part of your text matches part of a command (fuzzy matching).
- **Why it's awesome:** It makes the tool user-friendly! It prints out 3 suggestions of what you *might* have meant.

### Block 5: The Safety Net (Logging)
```python
# Configure basic logging to catch errors without crashing
logging.basicConfig(filename='agent_errors.log', level=logging.ERROR, 
                    format='%(asctime)s - %(levelname)s - %(message)s')
```
- **What it does:** It creates a secret notebook (`agent_errors.log`) where the system writes down if something breaks.
- **Why we need it:** If the program crashes, you (or a developer) can open this file and see *exactly* what time it crashed (`%(asctime)s`) and why (`%(message)s`). 

### Block 6: The Setup Phase (Inside `main()`)
```python
def main():
    print("Starting up the agent...")
    
    # 1. Load memory
    memory_sys = MemorySystem()
    print("Memory loaded.")
    
    # 2. Authenticate Gmail
    service = authenticate_gmail()
    if not service:
        print("Failed to authenticate with Gmail. Please check your credentials.json and run again.")
        sys.exit(1)
    print("Gmail authenticated successfully.")
```
- **What it does:** This is the beginning of the program. It wakes up the Memory system. Then, it tries to log into Gmail using `authenticate_gmail()`.
- **What if it fails?**: If your Google password file (`credentials.json`) is missing, `service` will be empty. The program politely prints an error and stops completely (`sys.exit(1)`).

### Block 7: The Infinite Loop
```python
    # 3. Main conversation loop
    while True:
        try:
            user_input = input("\nYou: ").strip()
            
            if user_input.lower() in ['exit', 'quit']:
                print("Goodbye!")
                break
```
- **What it does:** The `while True:` creates a loop that runs forever until you stop it. It prints `You: ` and waits for you to type. If you type 'exit', it breaks the loop and closes.
- **Why we need it:** Without this loop, the program would run once, do one command, and then close immediately. We want the agent to stay awake.

### Block 8: Executing the Action
```python
            action = recognize_command(user_input)
            
            if action:
                # Bypass understand_intent for these strict commands
                intent_dict = {"action": action, "parameters": {}}
                execute_plan(service, memory_sys, intent_dict)
            else:
                pass
```
- **What it does:** It passes your text to the `recognize_command` function. If it finds a match (like `SEND`), it creates a small data packet called `intent_dict` and hands it to `execute_plan` (which lives in `planner.py`).
- **Feature History:** Previously, the `user_input` went directly to the AI `understand_intent()`. This was slow and sometimes the AI hallucinated. During the "Overhaul", we bypassed the AI for recognizing *what* action to do, and now we only use the AI *during* the execution (like when writing the actual email text).

### Block 9: Catching Disasters
```python
        except KeyboardInterrupt:
            print("\nGoodbye!")
            break
        except Exception as e:
            # Never crash completely
            logging.error(f"Unexpected error in main loop: {e}")
            print("\nOops! Something went wrong. Check agent_errors.log. Let's try another command.")
```
- **What it does:** `KeyboardInterrupt` happens if you press `Ctrl+C` to force-quit the program. Instead of throwing an ugly red error, it politely says Goodbye. 
- **The Catch-All:** The `except Exception as e` catches literally *any* other bug. It logs the bug secretly and tells the user "Oops! Let's try another command", keeping the program running!


---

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


---

# Chapter 3: The Hands - Part A (Connecting to Gmail)

The Artificial Intelligence can think all day long, but it needs "hands" to actually touch your Gmail account. This is handled entirely by the `gmail/` folder. This chapter covers how the agent logs in (`auth.py`), reads emails (`reader.py`), and sends them (`sender.py`).

## 1. `gmail/auth.py` (The Security Guard)
Before any code can touch your inbox, it needs Google's permission.

### Block 1: Scopes
```python
import os
import os.path
from google.auth.transport.requests import Request
from google.oauth2.credentials import Credentials
from google_auth_oauthlib.flow import InstalledAppFlow
from googleapiclient.discovery import build
import logging

# We ask for full access to Gmail so the agent can read, send, delete, and manage labels.
SCOPES = ['https://mail.google.com/']
```
- **What it does:** It imports the Google security libraries and defines a `SCOPE`. The scope `https://mail.google.com/` means "Give this app total control over the Gmail account."
- **Why we need it:** Google won't just let any Python script into your email. You have to explicitly declare what level of access you want.

### Block 2: Checking for the Saved Token
```python
def authenticate_gmail():
    creds = None
    
    # The file token.json stores the user's access and refresh tokens.
    if os.path.exists('token.json'):
        try:
            creds = Credentials.from_authorized_user_file('token.json', SCOPES)
        except Exception as e:
            logging.error(f"Error reading token.json: {e}")
```
- **What it does:** It checks if a file named `token.json` exists in your folder. If it does, it tries to log in automatically.
- **Why we need it:** You don't want to log into your Google account in a web browser *every single time* you run the program! The `token.json` acts as a saved browser cookie.

### Block 3: The Login Flow
```python
    if not creds or not creds.valid:
        if creds and creds.expired and creds.refresh_token:
            creds.refresh(Request())
        
        # If refreshing failed or we don't have creds, run the local server flow.
        if not creds:
            if not os.path.exists('credentials.json'):
                print("ERROR: credentials.json file is missing.")
                return None
            
            flow = InstalledAppFlow.from_client_secrets_file('credentials.json', SCOPES)
            creds = flow.run_local_server(port=0)

        # Save the credentials for the next run
        with open('token.json', 'w') as token:
            token.write(creds.to_json())
```
- **What it does:** If the saved token expired, it tries to invisibly refresh it. If it fails, or if it's your first time using the app, it looks for `credentials.json` (the developer key you download from Google Cloud). It then opens a browser window (`run_local_server`) asking you to click "Allow". After you click Allow, it saves a new `token.json`.

---

## 2. `gmail/reader.py` (The Eyes)
This file is responsible for fetching emails from the inbox.

### Block 4: The Get Emails Function
```python
def get_emails(service, query="", max_results=5, unread_only=False):
    if not service:
        return []

    if unread_only:
        query = f"is:unread {query}".strip()
```
- **What it does:** This is the main function. It takes a `query` (like when you type "from:amazon.com" in the Gmail search bar) and limits the results to 5 by default. If `unread_only` is true, it secretly adds `is:unread` to the search!

### Block 5: The Google API Call
```python
    try:
        # Request a list of messages that match the query
        results = service.users().messages().list(userId='me', q=query, maxResults=max_results).execute()
        messages = results.get('messages', [])
        
        email_list = []
        for msg in messages:
            msg_id = msg['id']
            # Get the full message details
            message = service.users().messages().get(userId='me', id=msg_id, format='full').execute()
```
- **What it does:** `service.users().messages().list()` asks Google for a list of Email IDs matching the query. Then, it loops through those IDs and calls `...messages().get()` to download the actual full text of the email.
- **Why it's weird:** Google's API doesn't just give you the whole email in one go when you search. It gives you a list of IDs. You have to ask for the contents of each ID one by one!

### Block 6: Finding the Subject and Sender
```python
            headers = message.get('payload', {}).get('headers', [])
            subject = "No Subject"
            sender = "Unknown Sender"
            
            # Find subject, sender, and date from the headers
            for header in headers:
                if header['name'].lower() == 'subject':
                    subject = header['value']
                elif header['name'].lower() == 'from':
                    sender = header['value']
```
- **What it does:** Emails are surprisingly complex. The "Subject" and "From" fields aren't just variables; they are hidden inside a list of `headers`. This code loops through the headers until it finds the ones called 'subject' and 'from'.

---

## 3. `gmail/sender.py` (The Mouth)
This file handles packaging the text into an email and firing it off.

### Block 7: Packaging the Email
```python
from email.message import EmailMessage

def create_message(to_email, subject, body_text, attachment_path=None):
    message = EmailMessage()
    message.set_content(body_text)
    message['To'] = to_email
    message['Subject'] = subject
```
- **What it does:** We use Python's built-in `EmailMessage` library to create a virtual email. We set the content (the body), the To address, and the Subject.

### Block 8: Base64 Encoding
```python
    # Encode the message into base64 format required by Gmail API
    encoded_message = base64.urlsafe_b64encode(message.as_bytes()).decode()
    return {'raw': encoded_message}
```
- **What it does:** It turns the email into raw bytes, then converts those bytes into a long, scrambled-looking string of letters and numbers called "Base64". 
- **Why we need it:** The internet (and Google) doesn't transport emails as plain English over the API. It requires emails to be encoded into Base64 so special characters (like emojis or accents) don't break the system.

### Block 9: Sending It
```python
def send_email(service, to_email, subject, body_text, attachment_path=None):
    try:
        raw_message = create_message(to_email, subject, body_text, attachment_path)
        sent_message = service.users().messages().send(userId='me', body=raw_message).execute()
        return sent_message
```
- **What it does:** It takes the Base64 "raw_message" and finally calls `...messages().send()`. Boom! The email flies across the internet to the recipient.


---

# Chapter 4: The Hands - Part B (Inbox Management)

Beyond just reading and sending, the agent can organize your digital life. This involves handling Drafts, Labels, Search, and Deletion.

## 1. `gmail/drafts.py` (The Unfinished Business)
Sometimes you don't want the AI to send an email immediately. You just want it saved so you can review it on your phone later.

### Block 1: Creating a Draft
```python
import logging
from gmail.sender import create_message

def create_draft(service, to_email, subject, body_text):
    # We reuse the create_message function from sender.py to build the email content
    raw_message = create_message(to_email, subject, body_text)
    
    draft = {
        'message': raw_message
    }
    
    # Call the Gmail API to create the draft
    created_draft = service.users().drafts().create(userId='me', body=draft).execute()
    return created_draft
```
- **What it does:** It uses the same `create_message()` function we saw in Chapter 3 to format the email. But instead of sending it, it wraps it in a dictionary `{'message': raw_message}` and calls `drafts().create()`.
- **Why it's smart:** Code reuse! By importing `create_message` from `sender.py`, we didn't have to rewrite the complex Base64 encoding logic.

## 2. `gmail/deleter.py` (The Trash Can)
This script is dangerous but necessary for cleaning up spam.

### Block 2: Batch Deletion
```python
def batch_delete_emails(service, message_ids):
    # Gmail allows batch deletion to delete many emails at once
    service.users().messages().batchDelete(userId='me', body={'ids': message_ids}).execute()
    return True
```
- **What it does:** If you want to delete 100 emails, calling "delete" 100 times is slow and might get your app temporarily banned by Google (rate limits). `batchDelete` takes a list of IDs and deletes them all in one single, fast API call.
- **Where it's used:** When you tell the AI "Delete all spam", the planner grabs all spam IDs and passes them to this function.

## 3. `gmail/labels.py` (The Organizer)
Labels are Gmail's version of Folders.

### Block 3: Creating and Attaching Labels
```python
def create_label(service, label_name):
    label_object = {
        'name': label_name,
        'labelListVisibility': 'labelShow',
        'messageListVisibility': 'show'
    }
    created_label = service.users().labels().create(userId='me', body=label_object).execute()
    return created_label

def attach_label_to_emails(service, email_ids, label_id):
    # Gmail API allows modifying messages in batch
    service.users().messages().batchModify(userId='me', body={
        'ids': email_ids,
        'addLabelIds': [label_id],
        'removeLabelIds': []
    }).execute()
```
- **What it does:** First, it creates a new Label and ensures it's visible in the Gmail sidebar (`labelShow`). Second, it uses `batchModify` to attach this label to multiple emails at once.
- **Feature History:** Older iterations of the agent tried to move emails into folders. But Gmail doesn't use real folders; it uses labels! When the user says "move this to the Work folder", the AI now knows to *attach the Work label* instead.

## 4. `gmail/search.py` & `filters.py` (The Finders)
*(Note: These files use the exact same logic as `reader.py`'s query system, so we won't repeat the code block.)*
- **What they do:** They allow the AI to construct complex Google Search queries like `from:boss@company.com subject:"Meeting"` and return the results directly to the AI Brain.


---

# Chapter 5: Memory & Security

One of the coolest features of this agent is that it remembers who you talk to and proves what it did. This is managed by `memory/memory.py` and `utils/proof.py`.

## 1. `memory/memory.py` (The Notebook)
When you tell the AI "Send an email to mom", how does it know Mom's email address? It looks in its memory notebook.

### Block 1: Initializing Memory
```python
class MemorySystem:
    def __init__(self, filepath="memory/memory.json"):
        self.filepath = filepath
        self.memory = {
            "contacts": {},
            "templates": {},
            "recurring": {},
            "my_profile": {}
        }
        self.load_memory()
```
- **What it does:** This creates an object (`MemorySystem`) that holds four empty dictionaries: contacts, templates, recurring tasks, and your personal profile. Then it immediately calls `load_memory()`.

### Block 2: Loading the Notebook
```python
    def load_memory(self):
        if os.path.exists(self.filepath):
            with open(self.filepath, 'r', encoding='utf-8') as f:
                data = json.load(f)
                self.memory.update(data)
        else:
            # If the file doesn't exist, create the directory if needed
            os.makedirs(os.path.dirname(self.filepath), exist_ok=True)
            self.save_memory()
```
- **What it does:** It looks for a file called `memory.json`. If it finds it, it reads the text and updates the empty dictionaries with the saved data. If it *doesn't* exist, it creates the folder and saves a blank notebook.
- **The Issue Before (Feature History):** During the "Automated Gmail Agent Overhaul", we had a bug where the system expected `contacts` to be a dictionary, but sometimes it was saved as a list, causing the program to crash. This was fixed by adding checks in `load_memory` to reset it if it was the wrong format.

### Block 3: Adding Memories
```python
    def add_contact(self, name, email):
        self.memory["contacts"][name] = email
        self.save_memory()

    def get_contact(self, name):
        contacts = self.memory.get("contacts", {})
        for contact_name, email in contacts.items():
            if contact_name.lower() == name.lower():
                return email
        return None
```
- **What it does:** `add_contact` takes a name and email, puts it in the dictionary, and saves the file. `get_contact` lets the agent retrieve an email just by providing the name.
- **Why it's smart:** It uses `.lower()` when checking the name. If you saved "Mom", but the AI searches for "mom", it will still find it!

## 2. `utils/proof.py` (The Audit Trail)
Because the AI is running locally and has full access to your email, you need to know exactly what it's doing behind the scenes.

### Block 4: Generating Proof
```python
def save_proof(action_name, result_details):
    # Create the proofs folder if it doesn't exist
    os.makedirs("proofs", exist_ok=True)
    
    # Generate a unique filename using the current date and time
    timestamp = datetime.datetime.now().strftime("%Y-%m-%d_%H-%M-%S")
    filename = f"proofs/{action_name}_{timestamp}.txt"
```
- **What it does:** It creates a folder called `proofs/`. Then, it uses your computer's clock (`datetime.now()`) to generate a unique filename, like `proofs/SEND_EMAIL_2026-05-06_14-30-00.txt`.

### Block 5: Writing the Receipt
```python
        with open(filename, "w", encoding='utf-8') as f:
            f.write("=== GMAIL AI AGENT PROOF ===\n")
            f.write(f"Time: {datetime.datetime.now().strftime('%Y-%m-%d %H:%M:%S')}\n")
            f.write(f"Action: {action_name.upper()}\n")
            f.write("Result details:\n")
            f.write("-" * 30 + "\n")
            f.write(str(result_details))
            f.write("\n" + "-" * 30 + "\n")
            f.write("Status: Completed\n")
```
- **What it does:** It opens the new file and writes a beautifully formatted text "receipt" of the action.
- **Why we need it:** If you wake up and wonder "Did the AI really send that email to my boss?", you can just open the `proofs` folder and read the exact receipt. This builds trust!


---

# Chapter 6: The Testing Suite

When building an AI that can automatically email your boss, you need to be 100% sure it works correctly. Developers use "Test Scripts" to check the AI in a safe environment. This project has two test files.

## 1. `test_suite.py` (Testing the Brain)
This script checks if the AI (Ollama) is responding properly and making the right decisions.

### Block 1: Connection and Brain Testing
```python
import ollama

def run_tests():
    report = []
    # Phase 2: Connection Testing
    try:
        for i in range(3):
            resp = ollama.chat(model="qwen3:latest", think=False, messages=[{"role": "user", "content": "say hi"}])
            report.append(f"- Connection Test {i+1}: Passed")
```
- **What it does:** It loops 3 times and simply says "hi" to the Ollama model.
- **Why we need it:** If the Ollama server isn't running on your computer, this test will fail immediately, warning the developer before they try to run the main application.

### Block 2: Checking AI Decision Making
```python
    commands = [
        "show my unread emails",
        "delete all spam emails",
        "create label called URGENT",
    ]
    for cmd in commands:
        for i in range(3):
            res = understand_intent(cmd, memory_context={})
            if res and 'action' in res:
                report.append(f"- Brain Test '{cmd}' (Run {i+1}): Passed -> {res['action']}")
```
- **What it does:** It throws fake commands at the AI (like "delete all spam") and checks if the AI correctly translates it into the JSON dictionary `{'action': 'DELETE'}`.
- **Feature History:** During the "Automated Gmail Agent Overhaul", we had issues with "parameter passing" where the AI forgot to include variables like the email address. This test ensures the AI strictly follows the JSON rules.

---

## 2. `test_email_flow.py` (Testing the Planner)
This file tests the step-by-step execution, ensuring that emails are drafted and sent properly.

### Block 3: Mocking User Input
```python
from unittest.mock import patch

def create_input_mock(responses):
    it = iter(responses)
    return lambda prompt="": next(it)
```
- **What it does:** This is a neat trick! Usually, the `planner.py` pauses and asks the user to type things like "What is your email?". But in an automated test, there is no human typing! `unittest.mock.patch` intercepts the `input()` function and automatically types the words in the `responses` list.

### Block 4: Simulating a Corporate Email Flow
```python
    try:
        inputs = [
            "test@gmail.com",
            "Somya",
            "project update meeting tomorrow at 3pm",
            "Test User",
            "test@gmail.com",
            "yes"
        ]
        with patch('builtins.input', side_effect=create_input_mock(inputs)):
            intent = {"action": "SEND", "parameters": {}}
            execute_plan(service, memory_sys, intent)
            print_result("Corporate Email", True)
```
- **What it does:** It pretends to be a user who wants to send a Corporate Email. It automatically feeds the email address, name, topic, and even types "yes" when asked for approval. If the AI successfully drafts and sends the email without crashing, the test prints `"Corporate Email: PASS"`.
- **Why it's awesome:** You can run this test script in 10 seconds to verify the entire system works end-to-end without having to manually type anything.


---

# Chapter 7: Project History & Major Bug Fixes

A project is never perfect on the first try! Over time, the Gmail AI Agent has undergone several massive overhauls and squashed some critical bugs. Understanding *what went wrong in the past* is the best way for a beginner to understand why the code looks the way it does today.

## 1. The Migration from Gemini to Ollama
**The Issue Before:** In early versions of this project, the agent relied entirely on the **Google Gemini API** (`gemini_handler.py`). This meant that every time you asked the AI to summarize an email or draft a reply, your personal text was sent to Google's servers over the internet.
**The Fix:** Privacy is paramount when dealing with emails. During the "Documenting Gmail Assistant Structure" session, the entire codebase was ripped out and rebuilt to use **Ollama** running the `qwen3:latest` model locally. Because the AI model now runs directly on your computer's hardware, your personal emails and drafts never leave your device (except when communicating directly with the official Gmail API).

## 2. The Infamous "Infinite Loop" Retry Bug
**The Issue Before:** AI models can sometimes be slow to respond or fail due to server load. To handle this, the original `gemini_handler.py` had a function called `_call_with_retry`. The bug? It used *recursion* (a function calling itself) incorrectly. If the API returned a 503 error, the function called itself to try again, which called itself again, creating an infinite loop that eventually crashed Python with a "Maximum Recursion Depth Exceeded" error.
**The Fix:** During the "Fixing Gemini API Retry Logic" session, the recursive function was completely rewritten into a safe, simple `for loop` that tries exactly 3 times with a forced `time.sleep()` delay. When the project migrated to Ollama, this robust loop architecture was kept and implemented as `_call_ollama_with_retry` in `agent/brain.py`.

## 3. The "Automated Gmail Agent Overhaul"
**The Issue Before:** Originally, the user typed a command, and the AI was entirely responsible for figuring out what to do. Unfortunately, the AI sometimes hallucinated. It would recognize the action as "SEND_EMAIL" but fail to extract the "parameters" (like the recipient's email address), causing the system to crash because `sender.py` received empty data. Furthermore, there was no way to prove what the AI had done while you weren't looking.
**The Fix:** This led to a massive architectural overhaul:
- **Strict Command Recognition:** The fuzzy-matching logic dictionary (`COMMANDS`) was added to `main.py` so the system instantly knows the intent without relying on the AI.
- **Interactive Drafting Loop:** Instead of blindly sending emails, `planner.py` was updated to ask for the user's explicit permission (`yes/no`) and allow for interactive rewriting.
- **Proof of Action System:** The `utils/proof.py` script was added to generate un-editable, timestamped `.txt` receipts every time the AI modifies the inbox, adding a crucial layer of accountability.

## 4. The Memory Corruption Bug
**The Issue Before:** The agent saves contacts in `memory.json`. If a user accidentally saved the contacts as a list (`['Mom', 'Dad']`) instead of a dictionary (`{'Mom': 'mom@email.com'}`), the `load_memory()` function would crash the next time it started.
**The Fix:** In `memory/memory.py`, checks were added using `isinstance()` to detect if the data was corrupted (e.g., a list instead of a dict). If it is corrupted, the system safely resets that specific memory bank to an empty dictionary `{}` instead of crashing the entire startup process.


---

