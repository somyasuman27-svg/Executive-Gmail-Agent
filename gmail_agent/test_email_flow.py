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
        # Verify SEND action now routes to create_draft autonomously
        with patch('gmail.drafts.create_draft') as mock_draft:
            mock_draft.return_value = {'id': 'test_corp_id'}
            intent = {
                "action": "SEND", 
                "parameters": {
                    "recipient_email": TEST_EMAIL,
                    "topic": "Leadership Weekly Update",
                    "email_type": "CORPORATE"
                }
            }
            execute_plan(service, memory_sys, intent)
            if mock_draft.called:
                print_result("Corporate Email", True)
            else:
                print_result("Corporate Email", False, "drafts.create_draft was not called")
    except Exception as e:
        print_result("Corporate Email", False, str(e))

    # --- TEST 2: Friendly Email ---
    print("\n--- TEST 2: Friendly Email ---")
    try:
        with patch('gmail.drafts.create_draft') as mock_draft:
            mock_draft.return_value = {'id': 'test_friendly_id'}
            intent = {
                "action": "SEND", 
                "parameters": {
                    "recipient_email": TEST_EMAIL,
                    "topic": "sharing funny video",
                    "recipient_name": "Test Friend",
                    "email_type": "FRIENDLY"
                }
            }
            execute_plan(service, memory_sys, intent)
            if mock_draft.called:
                print_result("Friendly Email", True)
            else:
                print_result("Friendly Email", False, "drafts.create_draft was not called")
    except Exception as e:
        print_result("Friendly Email", False, str(e))

    # --- TEST 3: Birthday Email ---
    print("\n--- TEST 3: Birthday Email ---")
    try:
        with patch('gmail.drafts.create_draft') as mock_draft:
            mock_draft.return_value = {'id': 'test_bday_id'}
            intent = {
                "action": "SEND", 
                "parameters": {
                    "recipient_email": TEST_EMAIL,
                    "topic": "happy birthday email",
                    "recipient_name": "Test Person",
                    "email_type": "CELEBRATION"
                }
            }
            execute_plan(service, memory_sys, intent)
            if mock_draft.called:
                print_result("Birthday Email", True)
            else:
                print_result("Birthday Email", False, "drafts.create_draft was not called")
    except Exception as e:
        print_result("Birthday Email", False, str(e))
        
    # --- TEST 4: Draft Saving ---
    print("\n--- TEST 4: Draft Saving ---")
    try:
        from gmail import drafts
        # We test the explicit DRAFT action here
        intent = {
            "action": "DRAFT", 
            "parameters": {
                "to": TEST_EMAIL,
                "subject": "Manual Test Draft",
                "body": "Draft saving test"
            }
        }
        execute_plan(service, memory_sys, intent)
        print_result("Draft Saving", True)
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
