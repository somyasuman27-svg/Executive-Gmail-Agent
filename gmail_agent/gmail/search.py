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
