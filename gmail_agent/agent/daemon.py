from apscheduler.schedulers.background import BackgroundScheduler
from gmail.auth import authenticate_gmail
from gmail.reader import get_emails
from utils.proof import save_proof
import logging
import datetime

def poll_inbox():
    """Background job to check for unread emails."""
    try:
        service = authenticate_gmail()
        if not service:
            logging.error("Daemon: Failed to authenticate with Gmail.")
            return

        unread_emails = get_emails(service, unread_only=True)
        if unread_emails:
            details = f"Found {len(unread_emails)} unread emails at {datetime.datetime.now()}.\n"
            for em in unread_emails:
                details += f"- From: {em['sender']}, Subject: {em['subject']}\n"
            
            save_proof("DAEMON_POLL", details)
            logging.info(f"Daemon: Found {len(unread_emails)} unread emails. Proof saved.")
        else:
            logging.info("Daemon: No new unread emails found.")

    except Exception as e:
        logging.error(f"Daemon Error: {e}")

def daily_briefing():
    """Background job to generate a daily executive digest at a scheduled time."""
    try:
        logging.info("Daemon: Starting scheduled daily briefing generation...")
        service = authenticate_gmail()
        if not service:
            return
        
        # Manually trigger the SUMMARIZE logic via planner
        from agent.planner import execute_plan
        from memory.memory import MemorySystem
        
        memory_sys = MemorySystem()
        intent_dict = {"action": "SUMMARIZE", "parameters": {}}
        execute_plan(service, memory_sys, intent_dict)
        logging.info("Daemon: Daily executive digest generated and drafted successfully.")
        
    except Exception as e:
        logging.error(f"Daemon Daily Briefing Error: {e}")

def start_daemon():
    """Initialize and start the background scheduler."""
    scheduler = BackgroundScheduler()
    # 1. Run every 15 minutes to log activity
    scheduler.add_job(poll_inbox, 'interval', minutes=15)
    
    # 2. Run every morning at 8:00 AM for the Priority Digest
    scheduler.add_job(daily_briefing, 'cron', hour=8, minute=0)
    
    scheduler.start()
    logging.info("Daemon: Background scheduler started (Polling: 15m, Briefing: 8:00 AM).")
    return scheduler
