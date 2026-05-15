# Chapter 4: The Hands - Part B (Inbox Management)

Beyond just reading and sending, the agent can organize your digital life. This involves handling Drafts, Labels, Search, and Deletion.

## 1. `gmail/drafts.py` (The Unfinished Business)
Sometimes you don't want the AI to send an email immediately. You just want it saved so you can review it on your phone later.

### Block 1: Creating a Draft
```python
import logging
from gmail.sender import create_message

def create_draft(service, to_email, subject, body_text):
    # We reuse the create_message function from sender.py to build the email content
    raw_message = create_message(to_email, subject, body_text)
    
    draft = {
        'message': raw_message
    }
    
    # Call the Gmail API to create the draft
    created_draft = service.users().drafts().create(userId='me', body=draft).execute()
    return created_draft
```
- **What it does:** It uses the same `create_message()` function we saw in Chapter 3 to format the email. But instead of sending it, it wraps it in a dictionary `{'message': raw_message}` and calls `drafts().create()`.
- **Why it's smart:** Code reuse! By importing `create_message` from `sender.py`, we didn't have to rewrite the complex Base64 encoding logic.

## 2. `gmail/deleter.py` (The Trash Can)
This script is dangerous but necessary for cleaning up spam.

### Block 2: Batch Deletion
```python
def batch_delete_emails(service, message_ids):
    # Gmail allows batch deletion to delete many emails at once
    service.users().messages().batchDelete(userId='me', body={'ids': message_ids}).execute()
    return True
```
- **What it does:** If you want to delete 100 emails, calling "delete" 100 times is slow and might get your app temporarily banned by Google (rate limits). `batchDelete` takes a list of IDs and deletes them all in one single, fast API call.
- **Where it's used:** When you tell the AI "Delete all spam", the planner grabs all spam IDs and passes them to this function.

## 3. `gmail/labels.py` (The Organizer)
Labels are Gmail's version of Folders.

### Block 3: Creating and Attaching Labels
```python
def create_label(service, label_name):
    label_object = {
        'name': label_name,
        'labelListVisibility': 'labelShow',
        'messageListVisibility': 'show'
    }
    created_label = service.users().labels().create(userId='me', body=label_object).execute()
    return created_label

def attach_label_to_emails(service, email_ids, label_id):
    # Gmail API allows modifying messages in batch
    service.users().messages().batchModify(userId='me', body={
        'ids': email_ids,
        'addLabelIds': [label_id],
        'removeLabelIds': []
    }).execute()
```
- **What it does:** First, it creates a new Label and ensures it's visible in the Gmail sidebar (`labelShow`). Second, it uses `batchModify` to attach this label to multiple emails at once.
- **Feature History:** Older iterations of the agent tried to move emails into folders. But Gmail doesn't use real folders; it uses labels! When the user says "move this to the Work folder", the AI now knows to *attach the Work label* instead.

## 4. `gmail/search.py` & `filters.py` (The Finders)
*(Note: These files use the exact same logic as `reader.py`'s query system, so we won't repeat the code block.)*
- **What they do:** They allow the AI to construct complex Google Search queries like `from:boss@company.com subject:"Meeting"` and return the results directly to the AI Brain.
