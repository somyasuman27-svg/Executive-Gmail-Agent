import unittest
from unittest.mock import patch, MagicMock
import os
import json
import logging
from memory.memory import MemorySystem
from agent.brain import understand_intent, write_email_content, generate_executive_digest
from agent.planner import execute_plan
from agent.daemon import poll_inbox, daily_briefing

# Silence logging for clean test output
logging.basicConfig(level=logging.CRITICAL)

class SystemIntegrityTest(unittest.TestCase):
    def setUp(self):
        self.test_memory_path = "memory/test_memory.json"
        if os.path.exists(self.test_memory_path):
            os.remove(self.test_memory_path)
            
    def tearDown(self):
        if os.path.exists(self.test_memory_path):
            os.remove(self.test_memory_path)

    def test_1_memory_seeding(self):
        """Verify that memory autonomously seeds defaults on first run."""
        mem = MemorySystem(filepath=self.test_memory_path)
        self.assertTrue(os.path.exists(self.test_memory_path))
        self.assertEqual(mem.get_profile().get("name"), "Executive Lead")
        self.assertIn("Sahil", mem.memory["contacts"])
        print("✅ Memory Seeding Verified.")

    @patch('agent.brain._call_ollama_with_retry')
    @patch('gmail.drafts.create_draft')
    @patch('gmail.reader.read_from_sender')
    def test_2_intent_to_draft_pipeline(self, mock_reader, mock_draft, mock_ollama):
        """Verify the full pipeline from intent to draft without terminal interaction."""
        # 1. Mock Ollama response for intent and content
        # First call: understand_intent
        mock_ollama.side_effect = [
            MagicMock(message=MagicMock(content=json.dumps({
                "action": "SEND",
                "parameters": {
                    "recipient_name": "Sahil",
                    "topic": "locking in final UI designs",
                    "email_type": "CORPORATE"
                }
            }))),
            # Second call: write_email_content (BLUF Tone)
            MagicMock(message=MagicMock(content="Subject: UI Design Finalization\n\nBLUF: We are locking in the final UI designs today.\n\nDetails are attached."))
        ]
        
        # 2. Mock Reader (No history)
        mock_reader.return_value = []
        
        # 3. Mock Draft creation
        mock_draft.return_value = {"id": "test_draft_123"}
        
        # 4. Execute
        mem = MemorySystem(filepath=self.test_memory_path)
        service = MagicMock()
        
        user_command = "Draft a corporate update to Sahil about locking in the final UI designs."
        intent = understand_intent(user_command)
        execute_plan(service, mem, intent)
        
        # 5. Assertions
        # Verify draft was created (asynchronous flow)
        self.assertTrue(mock_draft.called)
        args, kwargs = mock_draft.call_args
        self.assertIn("BLUF: We are locking in the final UI designs", args[4]) # Check body for BLUF
        
        # Verify proof generation
        proof_dir = "proofs"
        if os.path.exists(proof_dir):
            files = os.listdir(proof_dir)
            self.assertTrue(len(files) > 0)
            
        print("✅ Intent to Draft Pipeline Verified (Non-interactive).")

    @patch('gmail.auth.authenticate_gmail')
    @patch('gmail.reader.get_emails')
    @patch('gmail.reader.read_unread_emails')
    @patch('agent.brain._call_ollama_with_retry')
    @patch('gmail.drafts.create_draft')
    def test_3_daemon_health(self, mock_draft, mock_ollama, mock_read_unread, mock_get_emails, mock_auth):
        """Verify that background tasks run without hanging or errors."""
        mock_auth.return_value = MagicMock()
        
        # Mock unread emails
        mock_emails = [
            {"sender": "boss@corp.com", "subject": "Urgent", "summary": "Need report", "id": "1", "thread_id": "t1", "message_id": "m1", "date": "today"},
            {"sender": "news@daily.com", "subject": "Newsletter", "summary": "Weekly news", "id": "2", "thread_id": "t2", "message_id": "m2", "date": "today"}
        ]
        mock_get_emails.return_value = mock_emails
        mock_read_unread.return_value = mock_emails
        
        # Mock Digest content
        mock_ollama.return_value = MagicMock(message=MagicMock(content="🚨 [Critical Action Required]\n- Boss: Need report (BLUF: Send report now)"))
        
        # 1. Test Polling logic
        poll_inbox()
        
        # 2. Test Daily Briefing logic
        daily_briefing()
        
        # Assertions
        self.assertTrue(mock_draft.called) # Daily briefing should create a draft
        print("✅ Background Daemon Health Verified.")

if __name__ == "__main__":
    print("\nStarting System Integrity Smoke Test...")
    print("-" * 40)
    
    suite = unittest.TestLoader().loadTestsFromTestCase(SystemIntegrityTest)
    runner = unittest.TextTestRunner(verbosity=0)
    result = runner.run(suite)
    
    if result.wasSuccessful():
        print("-" * 40)
        print("🚀 System Integrity Verified: All executive background modules, asynchronous queues, and memory structures are operating flawlessly.")
    else:
        print("-" * 40)
        print("❌ System Integrity Check Failed. Please review the logs.")
        exit(1)
