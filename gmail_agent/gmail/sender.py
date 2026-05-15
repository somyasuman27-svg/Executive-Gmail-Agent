import base64
from email.message import EmailMessage
import logging
import mimetypes
import os

def create_message(sender_email, to_email, subject, body_text, attachment_path=None, thread_id=None, message_id=None):
    """
    Create an EmailMessage object with the given details.
    
    Args:
        sender_email: The sender's email address.
        to_email: The recipient's email address.
        subject: The subject of the email.
        body_text: The main text content of the email.
        attachment_path: Optional path to a file to attach.
        thread_id: Optional Gmail thread ID to reply to.
        message_id: Optional Message-ID header of the email being replied to.
        
    Returns:
        A dictionary containing the base64 encoded message and threadId if provided.
    """
    message = EmailMessage()
    message.set_content(body_text)
    message['To'] = to_email
    message['From'] = sender_email
    
    # If replying, ensure subject starts with Re: and headers are set
    if message_id:
        if not subject.lower().startswith("re:"):
            subject = f"Re: {subject}"
        message['In-Reply-To'] = message_id
        message['References'] = message_id
        
    message['Subject'] = subject

    # Add an attachment if a file path is provided
    if attachment_path:
        if not os.path.exists(attachment_path):
            logging.error(f"Requested attachment not found on disk: {attachment_path}")
            raise FileNotFoundError("Requested attachment not found on disk")

        try:
            type_subtype, _ = mimetypes.guess_type(attachment_path)
            maintype, subtype = type_subtype.split('/') if type_subtype else ('application', 'octet-stream')

            with open(attachment_path, 'rb') as fp:
                attachment_data = fp.read()

            message.add_attachment(
                attachment_data,
                maintype=maintype,
                subtype=subtype,
                filename=os.path.basename(attachment_path)
            )
        except Exception as e:
            logging.error(f"Error attaching file {attachment_path}: {e}")
            raise 

    encoded_message = base64.urlsafe_b64encode(message.as_bytes()).decode()
    body = {'raw': encoded_message}
    if thread_id:
        body['threadId'] = thread_id
        
    return body

def send_email(service, sender_email, to_email, subject, body_text, attachment_path=None, thread_id=None, message_id=None):
    """
    Send an email using the Gmail API.
    
    Args:
        service: The authenticated Gmail service object.
        sender_email: The sender's email address.
        to_email: The recipient's email address.
        subject: The subject of the email.
        body_text: The main text content of the email.
        attachment_path: Optional path to a file to attach.
        thread_id: Optional thread ID to reply to.
        message_id: Optional Message-ID header to reply to.
        
    Returns:
        A dictionary containing the sent message ID, or None if failed.
    """
    if not service:
        return None
        
    try:
        # Create the encoded message with threading info
        raw_message = create_message(sender_email, to_email, subject, body_text, attachment_path, thread_id, message_id)
        
        # Send the message through the Gmail API
        sent_message = service.users().messages().send(userId='me', body=raw_message).execute()
        print(f"Email successfully sent to {to_email}. Message ID: {sent_message.get('id')}")
        return sent_message
        
    except Exception as e:
        logging.error(f"Error sending email to {to_email}: {e}")
        return None
