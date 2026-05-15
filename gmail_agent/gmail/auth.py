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
