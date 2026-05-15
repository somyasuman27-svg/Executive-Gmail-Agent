## gmail_agent/memory/memory.py

`python
import json
import os
import logging

class MemorySystem:
    """
    A simple memory system for the Gmail AI Agent.
    Saves contacts, templates, and recurring tasks into a local memory.json file.
    """
    
    def __init__(self, filepath="memory/memory.json"):
        self.filepath = filepath
        self.memory = {
            "contacts": {},
            "templates": {},
            "recurring": {},
            "my_profile": {}
        }
        self.load_memory()

    def load_memory(self):
        """Load memory from the JSON file at startup."""
        if os.path.exists(self.filepath):
            try:
                with open(self.filepath, 'r', encoding='utf-8') as f:
                    data = json.load(f)
                    if isinstance(data.get("contacts"), list):
                        data["contacts"] = {}
                    if isinstance(data.get("templates"), list):
                        data["templates"] = {}
                    # Update our in-memory dictionary with the file contents
                    self.memory.update(data)
            except Exception as e:
                logging.error(f"Error loading memory.json: {e}")
        else:
            # If the file doesn't exist, create the directory if needed
            os.makedirs(os.path.dirname(self.filepath), exist_ok=True)
            self.save_memory()

    def save_memory(self):
        """Save the current memory dictionary into the JSON file."""
        try:
            with open(self.filepath, 'w', encoding='utf-8') as f:
                json.dump(self.memory, f, indent=2)
        except Exception as e:
            logging.error(f"Error saving memory.json: {e}")

    def add_contact(self, name, email):
        """Save a new important contact."""
        self.memory["contacts"][name] = email
        self.save_memory()

    def add_template(self, name, text):
        """Save an email template."""
        self.memory["templates"][name] = text
        self.save_memory()

    def add_recurring_task(self, name, description):
        """Save a recurring task reminder."""
        self.memory["recurring"][name] = description
        self.save_memory()

    def get_all_memory(self):
        """Return the whole memory dictionary (useful for giving context to the AI)."""
        return self.memory

    def save_profile(self, profile_data):
        """Save or update the user's profile details."""
        if "my_profile" not in self.memory:
            self.memory["my_profile"] = {}
        self.memory["my_profile"].update(profile_data)
        self.save_memory()

    def get_profile(self):
        """Get the user's profile details."""
        return self.memory.get("my_profile", {})

    def get_contact(self, name):
        """Look up a contact's email by name (case-insensitive search)."""
        contacts = self.memory.get("contacts", {})
        for contact_name, email in contacts.items():
            if contact_name.lower() == name.lower():
                return email
        return None
`

## gmail_agent/utils/proof.py

`python
import os
import datetime
import logging

def save_proof(action_name, result_details):
    """
    Save proof of an action after it happens.
    Writes a .txt file in the 'proofs' folder containing the timestamp,
    the action performed, and the results.
    """
    # Create the proofs folder if it doesn't exist
    os.makedirs("proofs", exist_ok=True)
    
    # Generate a unique filename using the current date and time
    timestamp = datetime.datetime.now().strftime("%Y-%m-%d_%H-%M-%S")
    filename = f"proofs/{action_name}_{timestamp}.txt"
    
    try:
        with open(filename, "w", encoding='utf-8') as f:
            f.write("=== GMAIL AI AGENT PROOF ===\n")
            f.write(f"Time: {datetime.datetime.now().strftime('%Y-%m-%d %H:%M:%S')}\n")
            f.write(f"Action: {action_name.upper()}\n")
            f.write("Result details:\n")
            f.write("-" * 30 + "\n")
            f.write(str(result_details))
            f.write("\n" + "-" * 30 + "\n")
            f.write("Status: Completed\n")
    except Exception as e:
        logging.error(f"Failed to save proof: {e}")
`

## gmail_agent/test_email_flow.py

`python
import sys
import io
import unittest
from unittest.mock import patch
import json
import logging

from main import recognize_command
from agent.planner import execute_plan
from memory.memory import MemorySystem
from gmail.auth import authenticate_gmail
from agent.brain import _call_ollama_with_retry

TEST_EMAIL = "somayasuman3@gmail.com"

results = {
    "Corporate Email": "FAIL",
    "Friendly Email": "FAIL",
    "Birthday Email": "FAIL",
    "Draft Saving": "FAIL",
    "Commands": "FAIL",
    "Memory": "FAIL",
    "Ollama": "FAIL",
}

def print_result(test_name, success, error_msg=""):
    status = "PASS" if success else "FAIL"
    results[test_name] = status
    print(f"{test_name}: {status}")
    if not success:
        print(f"  Error: {error_msg}")

def run_tests():
    print("Running tests...\n")
    
    service = authenticate_gmail()
    if not service:
        print("Failed to authenticate with Gmail.")
        return
        
    memory_sys = MemorySystem()
    
    # --- TEST 7: Ollama Connection ---
    print("--- TEST 7: Ollama Connection ---")
    try:
        success_count = 0
        for i in range(5):
            res = _call_ollama_with_retry([{"role": "user", "content": "hello"}], model="qwen3:latest")
            if res and hasattr(res, 'message') and res.message.content:
                success_count += 1
        if success_count == 5:
            print_result("Ollama", True)
        else:
            print_result("Ollama", False, "Not all 5 requests succeeded")
    except Exception as e:
        print_result("Ollama", False, str(e))
        
    # --- TEST 6: Memory ---
    print("\n--- TEST 6: Memory ---")
    try:
        memory_sys.add_contact("Test User Mem", TEST_EMAIL)
        email = memory_sys.get_contact("Test User Mem")
        if email == TEST_EMAIL:
            print_result("Memory", True)
        else:
            print_result("Memory", False, f"Expected {TEST_EMAIL}, got {email}")
    except Exception as e:
        print_result("Memory", False, str(e))

    # --- TEST 5: Commands ---
    print("\n--- TEST 5: Commands ---")
    try:
        if recognize_command("write email") == "SEND" and \
           recognize_command("search inbox") == "SEARCH" and \
           recognize_command("help") == "HELP":
            print_result("Commands", True)
        else:
            print_result("Commands", False, "Command recognition failed")
    except Exception as e:
        print_result("Commands", False, str(e))

    def create_input_mock(responses):
        it = iter(responses)
        return lambda prompt="": next(it)

    # --- TEST 1: Corporate Email ---
    print("\n--- TEST 1: Corporate Email ---")
    try:
        memory_sys.memory["my_profile"] = {} # clear profile to test prompt
        inputs = [
            TEST_EMAIL, # Prompted because to_email is missing
            "yes"       # "Send this email? yes or no"
        ]
        with patch('builtins.input', side_effect=create_input_mock(inputs)):
            intent = {"action": "SEND", "parameters": {}}
            execute_plan(service, memory_sys, intent)
            print_result("Corporate Email", True)
    except StopIteration:
        print_result("Corporate Email", False, "Input prompt mismatch")
    except Exception as e:
        print_result("Corporate Email", False, str(e))

    # --- TEST 2: Friendly Email ---
    print("\n--- TEST 2: Friendly Email ---")
    try:
        inputs = [
            "sharing funny video",
            "Test Friend",
            TEST_EMAIL,
            "yes"
        ]
        with patch('builtins.input', side_effect=create_input_mock(inputs)):
            intent = {"action": "SEND", "parameters": {}}
            execute_plan(service, memory_sys, intent)
            print_result("Friendly Email", True)
    except StopIteration:
        print_result("Friendly Email", False, "Input prompt mismatch")
    except Exception as e:
        print_result("Friendly Email", False, str(e))

    # --- TEST 3: Birthday Email ---
    print("\n--- TEST 3: Birthday Email ---")
    try:
        inputs = [
            "happy birthday email",
            "Test Person",
            TEST_EMAIL,
            "yes"
        ]
        with patch('builtins.input', side_effect=create_input_mock(inputs)):
            intent = {"action": "SEND", "parameters": {}}
            execute_plan(service, memory_sys, intent)
            print_result("Birthday Email", True)
    except StopIteration:
        print_result("Birthday Email", False, "Input prompt mismatch")
    except Exception as e:
        print_result("Birthday Email", False, str(e))
        
    # --- TEST 4: Draft Saving ---
    print("\n--- TEST 4: Draft Saving ---")
    try:
        from gmail import drafts
        intent = {
            "action": "DRAFT", 
            "parameters": {
                "to": TEST_EMAIL,
                "subject": "Test Draft",
                "body": "Draft saving test"
            }
        }
        execute_plan(service, memory_sys, intent)
        draft_list = drafts.list_drafts(service)
        if len(draft_list) > 0:
            print_result("Draft Saving", True)
        else:
            print_result("Draft Saving", False, "Draft not saved properly")
    except Exception as e:
        print_result("Draft Saving", False, str(e))
        
    print("\n================ FINAL REPORT ================")
    passed = 0
    for i, (name, res) in enumerate(results.items()):
        print(f"Test {i+1} {name}: {res}")
        if res == "PASS": passed += 1
        
    print(f"\nTotal passed: {passed} out of 7")
    print(f"Total failed: {7 - passed} out of 7")
    
if __name__ == "__main__":
    run_tests()
`

## gmail_agent/test_suite.py

`python
import time
import sys
import json

from agent.brain import understand_intent, write_email_content
import ollama

def run_tests():
    report = []
    report.append("# Ollama Integration Test Report\n")
    
    failed_count = 0
    # Phase 2: Connection Testing
    print("Running Phase 2: Connection Testing...")
    try:
        for i in range(3):
            start = time.time()
            resp = ollama.chat(model="qwen3:latest", think=False, messages=[{"role": "user", "content": "say hi"}])
            dur = time.time() - start
            report.append(f"- Connection Test {i+1}: Passed ({dur:.2f}s)")
    except Exception as e:
        report.append(f"- Connection Test Failed: {e}")
        failed_count += 1
        
    # Phase 3 & 4: Response Quality and Agent Brain
    print("Running Phase 3 & 4: Brain Testing...")
    commands = [
        "show my unread emails",
        "send email to boss about meeting",
        "delete all spam emails",
        "create label called URGENT",
        "search emails from john@company.com",
        "remember that boss email is boss@company.com",
        "summarize my inbox"
    ]
    
    for cmd in commands:
        for i in range(3):
            res = understand_intent(cmd, memory_context={})
            if res and 'action' in res:
                report.append(f"- Brain Test '{cmd}' (Run {i+1}): Passed -> {res['action']}")
            else:
                report.append(f"- Brain Test '{cmd}' (Run {i+1}): Failed")
                failed_count += 1
                
    # Phase 5: Email Writing
    print("Running Phase 5: Email Writing...")
    styles = [
        "Write a formal email asking for vacation next week",
        "Write a casual email to John saying hi",
        "Write a short email confirming receipt"
    ]
    for style in styles:
        for i in range(3):
            res = write_email_content(
                topic=style, 
                email_type="CORPORATE", 
                recipient_name="John", 
                recipient_relation="Colleague", 
                sender_profile={"name": "Test User"}
            )
            if res and len(res) > 10:
                report.append(f"- Email Test '{style}' (Run {i+1}): Passed")
            else:
                report.append(f"- Email Test '{style}' (Run {i+1}): Failed")
                failed_count += 1

    # Phase 6: Stress Testing
    print("Running Phase 6: Stress Testing...")
    for i in range(10):
        res = understand_intent("show my unread emails", memory_context={})
        if res and res.get('action') == 'READ':
            report.append(f"- Stress Test (Run {i+1}): Passed")
        else:
            report.append(f"- Stress Test (Run {i+1}): Failed")
            failed_count += 1

    if failed_count == 0:
        report.append("\nFinal Status: All phases fully passed.")
    else:
        report.append(f"\nFinal Status: Failed with {failed_count} errors.")
    
    # Write report
    with open('test_report.md', 'w') as f:
        f.write("\n".join(report))
        
    print("Tests completed successfully. Report written to test_report.md.")

if __name__ == "__main__":
    run_tests()
`

