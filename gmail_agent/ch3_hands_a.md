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
