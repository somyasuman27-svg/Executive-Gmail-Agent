## gmail_agent/gmail/auth.py

`python
import os
import os.path
from google.auth.transport.requests import Request
from google.oauth2.credentials import Credentials
from google_auth_oauthlib.flow import InstalledAppFlow
from googleapiclient.discovery import build
import logging

# We ask for full access to Gmail so the agent can read, send, delete, and manage labels.
SCOPES = ['https://mail.google.com/']

def authenticate_gmail():
    """
    Authenticate the user with Google and return the Gmail service object.
    This function looks for token.json to remember the login.
    If no valid token is found, it opens a browser for the user to log in.
    """
    creds = None
    
    # The file token.json stores the user's access and refresh tokens.
    # It is created automatically when the authorization flow completes for the first time.
    if os.path.exists('token.json'):
        try:
            creds = Credentials.from_authorized_user_file('token.json', SCOPES)
        except Exception as e:
            logging.error(f"Error reading token.json: {e}")

    # If there are no (valid) credentials available, let the user log in.
    if not creds or not creds.valid:
        if creds and creds.expired and creds.refresh_token:
            try:
                creds.refresh(Request())
            except Exception as e:
                logging.error(f"Error refreshing token: {e}")
                creds = None
        
        # If refreshing failed or we don't have creds, run the local server flow.
        if not creds:
            if not os.path.exists('credentials.json'):
                print("ERROR: credentials.json file is missing.")
                print("Please download it from Google Cloud Console and place it in the project root.")
                return None
            
            try:
                flow = InstalledAppFlow.from_client_secrets_file('credentials.json', SCOPES)
                creds = flow.run_local_server(port=0)
            except Exception as e:
                logging.error(f"Error during authentication flow: {e}")
                return None

        # Save the credentials for the next run
        try:
            with open('token.json', 'w') as token:
                token.write(creds.to_json())
        except Exception as e:
            logging.error(f"Error saving token.json: {e}")

    # Build and return the Gmail API service
    try:
        service = build('gmail', 'v1', credentials=creds)
        return service
    except Exception as e:
        logging.error(f"Error building Gmail service: {e}")
        return None
`

## gmail_agent/gmail/reader.py

`python
import base64
import logging

def get_emails(service, query="", max_results=5, unread_only=False):
    """
    Fetch emails from the user's Gmail inbox based on a search query.
    
    Args:
        service: The authenticated Gmail service object.
        query: Search keywords (e.g., "from:boss@company.com").
        max_results: The maximum number of emails to retrieve.
        unread_only: If True, only fetches unread emails.
        
    Returns:
        A list of dictionaries containing subject, sender, date, and a short summary.
    """
    if not service:
        return []

    if unread_only:
        query = f"is:unread {query}".strip()

    try:
        # Request a list of messages that match the query
        results = service.users().messages().list(userId='me', q=query, maxResults=max_results).execute()
        messages = results.get('messages', [])
        
        email_list = []
        for msg in messages:
            msg_id = msg['id']
            # Get the full message details
            message = service.users().messages().get(userId='me', id=msg_id, format='full').execute()
            
            headers = message.get('payload', {}).get('headers', [])
            subject = "No Subject"
            sender = "Unknown Sender"
            date = "Unknown Date"
            
            # Find subject, sender, and date from the headers
            for header in headers:
                if header['name'].lower() == 'subject':
                    subject = header['value']
                elif header['name'].lower() == 'from':
                    sender = header['value']
                elif header['name'].lower() == 'date':
                    date = header['value']
                    
            # Get a short preview (snippet) of the email body
            snippet = message.get('snippet', 'No summary available.')
            
            email_list.append({
                "id": msg_id,
                "subject": subject,
                "sender": sender,
                "date": date,
                "summary": snippet
            })
            
        return email_list

    except Exception as e:
        logging.error(f"Error reading emails: {e}")
        return []

def read_unread_emails(service, max_results=5):
    """Read only unread emails."""
    return get_emails(service, unread_only=True, max_results=max_results)

def read_from_sender(service, sender_email, max_results=5):
    """Read emails from a specific sender."""
    query = f"from:{sender_email}"
    return get_emails(service, query=query, max_results=max_results)

def read_inbox(service, max_results=5):
    """Read the latest emails in the inbox."""
    return get_emails(service, query="in:inbox", max_results=max_results)
`

## gmail_agent/gmail/sender.py

`python
import base64
from email.message import EmailMessage
import logging
import mimetypes
import os

def create_message(sender_email, to_email, subject, body_text, attachment_path=None):
    """
    Create an EmailMessage object with the given details.
    
    Args:
        sender_email: The sender's email address.
        to_email: The recipient's email address.
        subject: The subject of the email.
        body_text: The main text content of the email.
        attachment_path: Optional path to a file to attach.
        
    Returns:
        A base64 url-safe encoded string of the email message.
    """
    message = EmailMessage()
    message.set_content(body_text)
    message['To'] = to_email
    message['From'] = sender_email
    message['Subject'] = subject

    # Add an attachment if a file path is provided
    if attachment_path:
        if not os.path.exists(attachment_path):
            logging.error(f"Requested attachment not found on disk: {attachment_path}")
            raise FileNotFoundError("Requested attachment not found on disk")

        try:
            # Guess the file type so we know how to attach it
            type_subtype, _ = mimetypes.guess_type(attachment_path)
            maintype, subtype = type_subtype.split('/') if type_subtype else ('application', 'octet-stream')

            with open(attachment_path, 'rb') as fp:
                attachment_data = fp.read()

            # Add the file to the email
            message.add_attachment(
                attachment_data,
                maintype=maintype,
                subtype=subtype,
                filename=os.path.basename(attachment_path)
            )
        except Exception as e:
            logging.error(f"Error attaching file {attachment_path}: {e}")
            raise  # Re-raise to ensure the error is not silent if it's unexpected
    # Encode the message into base64 format required by Gmail API
    encoded_message = base64.urlsafe_b64encode(message.as_bytes()).decode()
    return {'raw': encoded_message}

def send_email(service, sender_email, to_email, subject, body_text, attachment_path=None):
    """
    Send an email using the Gmail API.
    
    Args:
        service: The authenticated Gmail service object.
        sender_email: The sender's email address.
        to_email: The recipient's email address.
        subject: The subject of the email.
        body_text: The main text content of the email.
        attachment_path: Optional path to a file to attach.
        
    Returns:
        A dictionary containing the sent message ID, or None if failed.
    """
    if not service:
        return None
        
    try:
        # Create the encoded message
        raw_message = create_message(sender_email, to_email, subject, body_text, attachment_path)
        
        # Send the message through the Gmail API
        sent_message = service.users().messages().send(userId='me', body=raw_message).execute()
        print(f"Email successfully sent to {to_email}. Message ID: {sent_message.get('id')}")
        return sent_message
        
    except Exception as e:
        logging.error(f"Error sending email to {to_email}: {e}")
        return None
`

## gmail_agent/gmail/labels.py

`python
import logging

def list_labels(service):
    """List all available labels in the user's Gmail account."""
    if not service:
        return []
    try:
        results = service.users().labels().list(userId='me').execute()
        labels = results.get('labels', [])
        return labels
    except Exception as e:
        logging.error(f"Error listing labels: {e}")
        return []

def create_label(service, label_name):
    """Create a new label with the given name."""
    if not service:
        return None
    try:
        label_object = {
            'name': label_name,
            'labelListVisibility': 'labelShow',
            'messageListVisibility': 'show'
        }
        created_label = service.users().labels().create(userId='me', body=label_object).execute()
        return created_label
    except Exception as e:
        logging.error(f"Error creating label '{label_name}': {e}")
        return None

def delete_label(service, label_id):
    """Delete a label by its ID."""
    if not service:
        return False
    try:
        service.users().labels().delete(userId='me', id=label_id).execute()
        return True
    except Exception as e:
        logging.error(f"Error deleting label ID {label_id}: {e}")
        return False

def attach_label_to_emails(service, email_ids, label_id):
    """Attach a specific label to a list of emails."""
    if not service or not email_ids or not label_id:
        return False
    try:
        # Gmail API allows modifying messages in batch
        service.users().messages().batchModify(userId='me', body={
            'ids': email_ids,
            'addLabelIds': [label_id],
            'removeLabelIds': []
        }).execute()
        return True
    except Exception as e:
        logging.error(f"Error attaching label {label_id} to emails: {e}")
        return False
`

## gmail_agent/gmail/search.py

`python
import logging

def search_emails(service, sender="", keyword="", date="", max_results=10):
    """
    Search for emails based on specific criteria.
    
    Args:
        service: The authenticated Gmail service object.
        sender: Optional sender email to search for.
        keyword: Optional keyword to search for in the email.
        date: Optional date string (e.g., "newer_than:2d", "after:2023/01/01").
        max_results: Maximum number of emails to return.
        
    Returns:
        A list of basic email info (id, snippet).
    """
    if not service:
        return []
        
    # Build the query string by combining the requested criteria
    query_parts = []
    if sender:
        query_parts.append(f"from:{sender}")
    if keyword:
        query_parts.append(keyword)
    if date:
        query_parts.append(date)
        
    query = " ".join(query_parts).strip()
    
    try:
        results = service.users().messages().list(userId='me', q=query, maxResults=max_results).execute()
        messages = results.get('messages', [])
        
        email_results = []
        for msg in messages:
            msg_id = msg['id']
            # Fetch the basic details for each message to show the snippet
            message = service.users().messages().get(userId='me', id=msg_id, format='metadata').execute()
            snippet = message.get('snippet', 'No preview available')
            
            email_results.append({
                "id": msg_id,
                "snippet": snippet
            })
            
        return email_results
    except Exception as e:
        logging.error(f"Error searching emails with query '{query}': {e}")
        return []
`

## gmail_agent/gmail/drafts.py

`python
import logging
from gmail.sender import create_message

def create_draft(service, sender_email, to_email, subject, body_text):
    """
    Save an email as a draft without sending it.
    """
    if not service:
        return None
    try:
        # We reuse the create_message function from sender.py to build the email content
        raw_message = create_message(sender_email, to_email, subject, body_text)
        
        draft = {
            'message': raw_message
        }
        
        # Call the Gmail API to create the draft
        created_draft = service.users().drafts().create(userId='me', body=draft).execute()
        return created_draft
    except Exception as e:
        logging.error(f"Error creating draft: {e}")
        return None

def list_drafts(service, max_results=10):
    """List all saved drafts."""
    if not service:
        return []
    try:
        results = service.users().drafts().list(userId='me', maxResults=max_results).execute()
        return results.get('drafts', [])
    except Exception as e:
        logging.error(f"Error listing drafts: {e}")
        return []

def send_draft(service, draft_id):
    """Send an existing draft by its ID."""
    if not service:
        return None
    try:
        body = {'id': draft_id}
        sent_message = service.users().drafts().send(userId='me', body=body).execute()
        return sent_message
    except Exception as e:
        logging.error(f"Error sending draft {draft_id}: {e}")
        return None

def delete_draft(service, draft_id):
    """Delete a draft permanently."""
    if not service:
        return False
    try:
        service.users().drafts().delete(userId='me', id=draft_id).execute()
        return True
    except Exception as e:
        logging.error(f"Error deleting draft {draft_id}: {e}")
        return False
`

## gmail_agent/gmail/deleter.py

`python
import logging

def get_emails_count_for_deletion(service, query):
    """
    Helper function to get all email IDs matching a query before deleting them.
    Used to show the user how many emails will be deleted.
    """
    if not service:
        return []
    try:
        results = service.users().messages().list(userId='me', q=query).execute()
        messages = results.get('messages', [])
        
        # Keep fetching if there are more pages
        page_count = 1
        while 'nextPageToken' in results and page_count < 10:
            page_token = results['nextPageToken']
            results = service.users().messages().list(userId='me', q=query, pageToken=page_token).execute()
            messages.extend(results.get('messages', []))
            page_count += 1
            
        return [msg['id'] for msg in messages]
    except Exception as e:
        logging.error(f"Error fetching emails for deletion: {e}")
        return []

def delete_specific_email(service, message_id):
    """Permanently delete a specific email by its ID."""
    if not service:
        return False
    try:
        service.users().messages().delete(userId='me', id=message_id).execute()
        return True
    except Exception as e:
        logging.error(f"Error deleting email {message_id}: {e}")
        return False

def batch_delete_emails(service, message_ids):
    """Permanently delete a list of emails."""
    if not service or not message_ids:
        return False
    try:
        # Gmail allows batch deletion to delete many emails at once
        service.users().messages().batchDelete(userId='me', body={'ids': message_ids}).execute()
        return True
    except Exception as e:
        logging.error(f"Error in batch deleting emails: {e}")
        return False

def delete_all_from_sender(service, sender_email):
    """
    Find all emails from a sender and delete them.
    Note: Always prompt the user for approval before calling this!
    """
    query = f"from:{sender_email}"
    ids = get_emails_count_for_deletion(service, query)
    if not ids:
        return 0
    success = batch_delete_emails(service, ids)
    return len(ids) if success else 0

def delete_all_spam(service):
    """
    Find all emails in the spam folder and delete them.
    """
    query = "in:spam"
    ids = get_emails_count_for_deletion(service, query)
    if not ids:
        return 0
    success = batch_delete_emails(service, ids)
    return len(ids) if success else 0
`

## gmail_agent/agent/daemon.py

`python
from apscheduler.schedulers.background import BackgroundScheduler
from gmail.auth import authenticate_gmail
from gmail.reader import get_emails
from utils.proof import save_proof
import logging
import datetime

def poll_inbox():
    """Background job to check for unread emails."""
    try:
        service = authenticate_gmail()
        if not service:
            logging.error("Daemon: Failed to authenticate with Gmail.")
            return

        unread_emails = get_emails(service, unread_only=True)
        if unread_emails:
            details = f"Found {len(unread_emails)} unread emails at {datetime.datetime.now()}.\n"
            for em in unread_emails:
                details += f"- From: {em['sender']}, Subject: {em['subject']}\n"
            
            save_proof("DAEMON_POLL", details)
            logging.info(f"Daemon: Found {len(unread_emails)} unread emails. Proof saved.")
        else:
            logging.info("Daemon: No new unread emails found.")

    except Exception as e:
        logging.error(f"Daemon Error: {e}")

def start_daemon():
    """Initialize and start the background scheduler."""
    scheduler = BackgroundScheduler()
    # Run every 15 minutes
    scheduler.add_job(poll_inbox, 'interval', minutes=15)
    scheduler.start()
    logging.info("Daemon: Background scheduler started (polling every 15 mins).")
    return scheduler
`

