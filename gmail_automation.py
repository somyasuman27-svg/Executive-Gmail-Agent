"""
Google Gmail Automation - Indeed Label Manager
===============================================
This script:
1. Authenticates with Google OAuth
2. Saves credentials as JSON
3. Creates a label named 'indeed'
4. Automatically applies the label to all Indeed-related emails

Setup Instructions:
1. Go to https://console.cloud.google.com/
2. Create a new project or select existing one
3. Enable "Gmail API" under APIs & Services > Library
4. Go to Credentials > Create Credentials > OAuth client ID
5. Download the credentials JSON file as 'client_secret.json'
6. Place it in the same directory as this script
7. Install dependencies: pip install google-auth google-auth-oauthlib google-api-python-client
"""

import json
from pathlib import Path

from google.auth.transport.requests import Request
from google.oauth2.credentials import Credentials
from google_auth_oauthlib.flow import InstalledAppFlow
from googleapiclient.discovery import build
from googleapiclient.errors import HttpError

# Gmail API scope - full access for labeling and settings
SCOPES = [
    "https://www.googleapis.com/auth/gmail.modify",
    "https://www.googleapis.com/auth/gmail.settings.basic"
]

# File paths
CLIENT_SECRET_FILE = "client_secret.json"
TOKEN_FILE = "token.json"


def authenticate_google():
    """
    Authenticate with Google OAuth and save credentials as JSON.
    Returns authenticated credentials object.
    """
    creds = None

    # Load saved credentials if they exist
    token_path = Path(TOKEN_FILE)
    if token_path.exists():
        print(f"Loading saved credentials from {TOKEN_FILE}...")
        with open(token_path, "r", encoding="utf-8") as token:
            token_data = json.load(token)
            creds = Credentials.from_authorized_user_info(token_data, SCOPES)

    # Refresh or re-authenticate if no valid credentials
    if not creds or not creds.valid:
        if creds and creds.expired and creds.refresh_token:
            print("Refreshing expired token...")
            try:
                creds.refresh(Request())
            except Exception as e:
                print(f"Token refresh failed: {e}")
                creds = None
        
        if not creds or not creds.valid:
            print("\n" + "=" * 50)
            print("GOOGLE AUTHENTICATION REQUIRED")
            print("=" * 50)
            print("\nOpening browser for authentication...")
            print("Please complete the login in your browser.\n")

            client_path = Path(CLIENT_SECRET_FILE)
            if not client_path.exists():
                print(f"\nERROR: {CLIENT_SECRET_FILE} not found!")
                print("Download it from Google Cloud Console:")
                print("  1. Go to https://console.cloud.google.com/")
                print("  2. Create/select a project")
                print("  3. Enable Gmail API")
                print("  4. Credentials > Create Credentials > OAuth client ID")
                print("  5. Application type: Desktop app")
                print(f"  6. Save as '{CLIENT_SECRET_FILE}' in this directory")
                return None

            flow = InstalledAppFlow.from_client_secrets_file(
                client_path, SCOPES
            )
            creds = flow.run_local_server(port=0, open_browser=True)

        # Save credentials as JSON for future use
        if creds and creds.valid:
            print(f"\nSaving credentials to {TOKEN_FILE}...")
            token_data = {
                "token": creds.token,
                "refresh_token": creds.refresh_token,
                "token_uri": creds.token_uri,
                "client_id": creds.client_id,
                "client_secret": creds.client_secret,
                "scopes": creds.scopes,
                "expiry": creds.expiry.isoformat() if creds.expiry else None
            }
            with open(token_path, "w", encoding="utf-8") as token:
                json.dump(token_data, token, indent=2)
            print(f"✓ Credentials saved successfully!")

    print("✓ Authentication successful!")
    return creds


def get_or_create_label(service, label_name, bg_color="#fb4c2f"):
    """Get existing label ID or create new one."""
    # First, try to find existing label
    response = service.users().labels().list(userId="me").execute()
    for label in response.get("labels", []):
        if label["name"].lower() == label_name.lower():
            print(f"✓ Found existing label '{label_name}' (ID: {label['id']})")
            return label["id"]

    # Create new label if not found
    print(f"Creating new label '{label_name}'...")
    label_object = {
        "labelListVisibility": "labelShow",
        "messageListVisibility": "show",
        "name": label_name,
        "color": {
            "textColor": "#ffffff",
            "backgroundColor": bg_color
        }
    }
    response = service.users().labels().create(userId="me", body=label_object).execute()
    print(f"✓ Label '{label_name}' created (ID: {response['id']})")
    return response["id"]


def search_emails(service, query, max_results=500):
    """Search Gmail for emails matching query."""
    try:
        response = service.users().messages().list(
            userId="me",
            q=query,
            maxResults=max_results
        ).execute()
        messages = response.get("messages", [])
        return messages
    except HttpError as error:
        print(f"Search error for '{query}': {error}")
        return []


def get_email_details(service, message_id):
    """Get email details."""
    try:
        message = service.users().messages().get(
            userId="me",
            id=message_id,
            format="metadata",
            metadataHeaders=["From", "Subject", "Date"]
        ).execute()

        headers = message.get("payload", {}).get("headers", [])
        result = {}
        for header in headers:
            if header["name"] == "From":
                result["from"] = header["value"]
            elif header["name"] == "Subject":
                result["subject"] = header["value"]
            elif header["name"] == "Date":
                result["date"] = header["value"]
        return result
    except Exception:
        return {}


def batch_apply_label_to_emails(service, message_ids, label_id):
    """Apply a label to multiple emails in batches of 1000."""
    if not message_ids:
        return True
        
    try:
        # Gmail API allows a max of 1000 IDs per batchModify request
        batch_size = 1000
        for i in range(0, len(message_ids), batch_size):
            batch = message_ids[i:i + batch_size]
            service.users().messages().batchModify(
                userId="me",
                body={
                    "ids": batch,
                    "addLabelIds": [label_id]
                }
            ).execute()
        return True
    except HttpError as error:
        print(f"Error in batchModify: {error}")
        return False


def create_gmail_filter(service, label_id, search_query):
    """Create a filter to automatically apply the label to future matching emails."""
    try:
        filter_req = {
            "criteria": {
                "query": search_query
            },
            "action": {
                "addLabelIds": [label_id]
            }
        }
        result = service.users().settings().filters().create(
            userId="me",
            body=filter_req
        ).execute()
        print(f"✓ Filter created successfully! (Filter ID: {result.get('id')})")
        return result
    except HttpError as error:
        # Check if it's just telling us the filter already exists
        if "already exists" in str(error).lower():
            print("✓ A filter with this query already exists.")
            return True
        print(f"Error creating filter: {error}")
        return None


def find_and_label_emails(service, label_id, label_name, search_query):
    """Find emails matching query and apply the label in bulk."""
    print(f"\nSearching Gmail for: {search_query}")
    print("-" * 50)

    # Let's grab up to 5000 emails instead of 500 since bulk is much faster
    messages = search_emails(service, search_query, max_results=5000)

    if not messages:
        print("No emails found matching this search.")
        return 0

    print(f"Found {len(messages)} emails\n")

    # Show first 5 emails as preview
    print("Preview (first 5 emails):")
    for i, msg in enumerate(messages[:5], 1):
        details = get_email_details(service, msg["id"])
        print(f"  {i}. From: {details.get('from', 'N/A')[:60]}")
        print(f"     Subject: {details.get('subject', 'N/A')[:60]}")
        print()

    # Extract all message IDs
    message_ids = [msg["id"] for msg in messages]

    print(f"Applying '{label_name}' label to {len(message_ids)} emails in bulk (this is very fast)...")
    success = batch_apply_label_to_emails(service, message_ids, label_id)

    if success:
        print(f"\n✓ Successfully applied the label to {len(message_ids)} existing emails!")
        return len(message_ids)
    else:
        print("\n✗ Failed to apply labels.")
        return 0


def main():
    """Main entry point."""
    print("=" * 50)
    print("GMAIL AUTOMATION: JOBS LABELER")
    print("=" * 50)

    # Authenticate
    creds = authenticate_google()
    if not creds:
        print("Authentication failed. Exiting.")
        return

    service = build("gmail", "v1", credentials=creds)

    # List of job platforms to process
    configs = [
        {
            "name": "indeed",
            "search_query": "indeed OR from:donotreply@jobalert.indeed.com",
            "color": "#fb4c2f"  # Indeed orange
        },
        {
            "name": "LINKED-IN JOBS",
            "search_query": "from:jobalerts-noreply@linkedin.com",
            "color": "#4986e7"  # LinkedIn blue
        }
    ]

    for config in configs:
        print("\n" + "=" * 50)
        print(f"PROCESSING: {config['name']}")
        print("=" * 50)
        
        # Create or get the label
        label_id = get_or_create_label(service, config["name"], config["color"])
        if not label_id:
            print(f"Failed to create/get label {config['name']}. Skipping.")
            continue

        # 1. Bulk apply label to all EXISTING emails
        find_and_label_emails(service, label_id, config["name"], config["search_query"])

        # 2. Create a Gmail Filter for FUTURE emails
        print(f"\nCREATING GMAIL FILTER FOR FUTURE EMAILS: {config['name']}")
        print("-" * 50)
        create_gmail_filter(service, label_id, config["search_query"])

    # Show all labels
    print("\n" + "=" * 50)
    print("GMAIL LABELS")
    print("=" * 50)
    response = service.users().labels().list(userId="me").execute()
    for label in response.get("labels", []):
        print(f"  • {label['name']} (ID: {label['id']})")


if __name__ == "__main__":
    main()
