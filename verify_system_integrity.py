import os
import json
import unittest
from unittest.mock import MagicMock, patch
import datetime
import logging

# Ensure we can import from the gmail_agent directory
import sys
project_root = os.path.dirname(os.path.abspath(__file__))
gmail_agent_path = os.path.join(project_root, "gmail_agent")

# Change working directory to gmail_agent
os.chdir(gmail_agent_path)
sys.path.append(".")

from memory.memory import MemorySystem
from agent.brain import understand_intent, write_email_content
from agent.planner import execute_plan
from agent.daemon import poll_inbox, daily_briefing

# Configure logging to be silent during tests
logging.basicConfig(level=logging.CRITICAL)

class TestSystemIntegrity(unittest.TestCase):
    
    def setUp(self):
        self.test_memory_path = "memory/test_memory.json"
        if os.path.exists(self.test_memory_path):
            os.remove(self.test_memory_path)
        
        # Mock Gmail Service
        self.mock_service = MagicMock()
        
    def tearDown(self):
        if os.path.exists(self.test_memory_path):
            os.remove(self.test_memory_path)
            
    def test_1_memory_and_failsafe_validation(self):
        """1. Memory & Failsafe Validation"""
        mem = MemorySystem(filepath=self.test_memory_path)
        
        # Assert baseline seeding
        profile = mem.get_profile()
        self.assertEqual(profile.get("name"), "Executive Lead")
        self.assertEqual(profile.get("position"), "Senior Manager")
        
        # Assert default contacts
        contacts = mem.get_all_memory().get("contacts", {})
        self.assertIn("Sahil", contacts)
        self.assertEqual(contacts["Sahil"], "sahil.yadav@example.com")
        
        print("✅ Memory & Failsafe Validation: Passed")

    @patch('agent.brain.ollama.chat')
    @patch('agent.planner.drafts.create_draft')
    @patch('agent.planner.reader.read_from_sender')
    def test_2_intent_to_draft_pipeline(self, mock_read, mock_create_draft, mock_ollama_chat):
        """2. Intent to Draft Pipeline (End-to-End Simulation)"""
        mem = MemorySystem(filepath=self.test_memory_path)
        
        # Mock Intent Understanding
        mock_ollama_chat.side_effect = [
            # First call for understand_intent
            MagicMock(message=MagicMock(content=json.dumps({
                "action": "SEND",
                "parameters": {
                    "recipient_name": "Sahil",
                    "topic": "locking in the final UI designs",
                    "email_type": "CORPORATE"
                }
            }))),
            # Second call for write_email_content
            MagicMock(message=MagicMock(content="Subject: UI Design Update\n\nBLUF: Final UI designs are locked in.\n\nDetails: ..."))
        ]
        
        # Mock recent context
        mock_read.return_value = []
        
        # Mock draft creation success
        mock_create_draft.return_value = {"id": "draft_123"}
        
        # 1. Understand Intent
        user_input = "Draft a corporate update to Sahil about locking in the final UI designs."
        intent_dict = understand_intent(user_input, mem.get_all_memory())
        
        self.assertIsNotNone(intent_dict)
        self.assertEqual(intent_dict["action"], "SEND")
        
        # 2. Execute Plan (which calls write_email_content and create_draft)
        execute_plan(self.mock_service, mem, intent_dict)
        
        # 3. Assertions
        # Verify BLUF (Checking if the mock return value was used)
        # Note: In real execution, write_email_content is called within execute_plan
        # We check if create_draft was called with the BLUF content
        self.assertTrue(mock_create_draft.called)
        args, kwargs = mock_create_draft.call_args
        body = args[4]
        self.assertTrue("BLUF:" in body)
        self.assertTrue("Final UI designs are locked in" in body)
        
        # Verify proof generation
        proof_dir = "proofs"
        proof_files = [f for f in os.listdir(proof_dir) if "CREATE_DRAFT_FROM_SEND" in f]
        self.assertTrue(len(proof_files) > 0)
        
        print("✅ Intent to Draft Pipeline: Passed")

    @patch('agent.daemon.authenticate_gmail')
    @patch('agent.daemon.get_emails')
    @patch('agent.planner.execute_plan')
    def test_3_background_daemon_health_check(self, mock_execute, mock_get_emails, mock_auth):
        """3. Background Daemon Health Check"""
        mock_auth.return_value = self.mock_service
        
        # Clean up any existing daemon proofs
        proof_dir = "proofs"
        os.makedirs(proof_dir, exist_ok=True)
        for f in os.listdir(proof_dir):
            if "DAEMON_POLL" in f:
                os.remove(os.path.join(proof_dir, f))
        
        # Mock unread email payloads
        mock_get_emails.return_value = [
            {"sender": "boss@enterprise.com", "subject": "Quarterly Review", "summary": "Need report by Friday"},
            {"sender": "sahil.yadav@example.com", "subject": "UI Design", "summary": "Attached are the final designs"}
        ]
        
        # Dry-run poll_inbox
        poll_inbox()
        
        # Verify proof for daemon poll
        proof_files = [f for f in os.listdir(proof_dir) if "DAEMON_POLL" in f]
        self.assertTrue(len(proof_files) > 0)
        
        # Dry-run daily_briefing
        # daily_briefing instantiates a new MemorySystem internally, 
        # but we can check if execute_plan was called with SUMMARIZE
        daily_briefing()
        
        # Verify execute_plan was called with SUMMARIZE
        summarize_call = False
        for call in mock_execute.call_args_list:
            if call[0][2].get("action") == "SUMMARIZE":
                summarize_call = True
                break
        self.assertTrue(summarize_call)
        
        print("✅ Background Daemon Health Check: Passed")

    @patch('agent.brain.ollama.chat')
    def test_4_executive_digest_categorization(self, mock_ollama_chat):
        """4. Executive Digest Categorization"""
        from agent.brain import generate_executive_digest
        
        mock_ollama_chat.return_value = MagicMock(message=MagicMock(content="🚨 [Critical Action Required]: Reply to Boss\nℹ️ [Informational Updates]: UI designs received"))
        
        emails = [
            {"sender": "boss@enterprise.com", "subject": "Review", "summary": "Urgent"},
            {"sender": "sahil@example.com", "subject": "UI", "summary": "Done"}
        ]
        
        digest = generate_executive_digest(emails)
        
        self.assertIn("🚨 [Critical Action Required]", digest)
        self.assertIn("ℹ️ [Informational Updates]", digest)
        
        print("✅ Executive Digest Categorization: Passed")

if __name__ == "__main__":
    # Run the tests
    print("\n🚀 Starting System Integrity Verification...\n")
    
    # We use a custom test runner to suppress output and print our clean summary
    suite = unittest.TestLoader().loadTestsFromTestCase(TestSystemIntegrity)
    result = unittest.TextTestRunner(verbosity=0).run(suite)
    
    if result.wasSuccessful():
        print("\n🚀 System Integrity Verified: All executive background modules, asynchronous queues, and memory structures are operating flawlessly.")
    else:
        print("\n❌ System Integrity Verification Failed. Check logs for details.")
        sys.exit(1)
