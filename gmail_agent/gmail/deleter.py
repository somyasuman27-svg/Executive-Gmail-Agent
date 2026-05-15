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
