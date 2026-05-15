import logging
from gmail.sender import create_message

def create_draft(service, sender_email, to_email, subject, body_text, thread_id=None, message_id=None):
    """
    Save an email as a draft without sending it.
    """
    if not service:
        return None
    try:
        # We reuse the create_message function from sender.py to build the email content
        raw_message = create_message(sender_email, to_email, subject, body_text, thread_id=thread_id, message_id=message_id)
        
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
