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
            
            thread_id = message.get('threadId')
            headers = message.get('payload', {}).get('headers', [])
            subject = "No Subject"
            sender = "Unknown Sender"
            date = "Unknown Date"
            msg_header_id = ""
            
            # Find subject, sender, date, and message-id from the headers
            for header in headers:
                name = header['name'].lower()
                if name == 'subject':
                    subject = header['value']
                elif name == 'from':
                    sender = header['value']
                elif name == 'date':
                    date = header['value']
                elif name == 'message-id':
                    msg_header_id = header['value']
                    
            # Get a short preview (snippet) of the email body
            snippet = message.get('snippet', 'No summary available.')
            
            email_list.append({
                "id": msg_id,
                "thread_id": thread_id,
                "message_id": msg_header_id,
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

def get_latest_context_for_contact(service, target_email):
    """
    Fetch the single most recent message thread for a specific contact.
    
    Args:
        service: The authenticated Gmail service object.
        target_email: The email address of the contact.
        
    Returns:
        A dictionary containing Subject, Date, and a cleaned Body string, or None.
    """
    if not service or not target_email:
        return None

    # Query both sent and received emails
    query = f"from:{target_email} OR to:{target_email}"
    try:
        results = service.users().messages().list(userId='me', q=query, maxResults=1).execute()
        messages = results.get('messages', [])
        
        if not messages:
            return None
            
        msg_id = messages[0]['id']
        message = service.users().messages().get(userId='me', id=msg_id, format='full').execute()
        
        headers = message.get('payload', {}).get('headers', [])
        subject = "No Subject"
        date = "Unknown Date"
        message_id = None
        
        for header in headers:
            name = header['name'].lower()
            if name == 'subject':
                subject = header['value']
            elif name == 'date':
                date = header['value']
            elif name == 'message-id':
                message_id = header['value']
                
        snippet = message.get('snippet', '')
        
        return {
            "Subject": subject,
            "Date": date,
            "Body": snippet,
            "thread_id": message.get('threadId'),
            "message_id": message_id
        }
    except Exception as e:
        logging.error(f"Error fetching context for {target_email}: {e}")
        return None
