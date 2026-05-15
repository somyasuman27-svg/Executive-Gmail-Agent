import logging

def list_filters(service):
    """List all filters in the user's Gmail account."""
    if not service:
        return []
    try:
        results = service.users().settings().filters().list(userId='me').execute()
        return results.get('filter', [])
    except Exception as e:
        logging.error(f"Error listing filters: {e}")
        return []

def create_filter(service, sender_email, label_id):
    """
    Create a filter to automatically attach a label to all emails from a specific sender.
    
    Args:
        service: The authenticated Gmail service object.
        sender_email: The email address to filter.
        label_id: The ID of the label to attach.
        
    Returns:
        The created filter object, or None if failed.
    """
    if not service:
        return None
    try:
        filter_obj = {
            'criteria': {
                'from': sender_email
            },
            'action': {
                'addLabelIds': [label_id]
            }
        }
        created_filter = service.users().settings().filters().create(userId='me', body=filter_obj).execute()
        return created_filter
    except Exception as e:
        logging.error(f"Error creating filter for {sender_email}: {e}")
        return None
