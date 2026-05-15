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
