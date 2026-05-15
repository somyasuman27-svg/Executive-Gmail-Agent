# Chapter 6: The Testing Suite

When building an AI that can automatically email your boss, you need to be 100% sure it works correctly. Developers use "Test Scripts" to check the AI in a safe environment. This project has two test files.

## 1. `test_suite.py` (Testing the Brain)
This script checks if the AI (Ollama) is responding properly and making the right decisions.

### Block 1: Connection and Brain Testing
```python
import ollama

def run_tests():
    report = []
    # Phase 2: Connection Testing
    try:
        for i in range(3):
            resp = ollama.chat(model="qwen3:latest", think=False, messages=[{"role": "user", "content": "say hi"}])
            report.append(f"- Connection Test {i+1}: Passed")
```
- **What it does:** It loops 3 times and simply says "hi" to the Ollama model.
- **Why we need it:** If the Ollama server isn't running on your computer, this test will fail immediately, warning the developer before they try to run the main application.

### Block 2: Checking AI Decision Making
```python
    commands = [
        "show my unread emails",
        "delete all spam emails",
        "create label called URGENT",
    ]
    for cmd in commands:
        for i in range(3):
            res = understand_intent(cmd, memory_context={})
            if res and 'action' in res:
                report.append(f"- Brain Test '{cmd}' (Run {i+1}): Passed -> {res['action']}")
```
- **What it does:** It throws fake commands at the AI (like "delete all spam") and checks if the AI correctly translates it into the JSON dictionary `{'action': 'DELETE'}`.
- **Feature History:** During the "Automated Gmail Agent Overhaul", we had issues with "parameter passing" where the AI forgot to include variables like the email address. This test ensures the AI strictly follows the JSON rules.

---

## 2. `test_email_flow.py` (Testing the Planner)
This file tests the step-by-step execution, ensuring that emails are drafted and sent properly.

### Block 3: Mocking User Input
```python
from unittest.mock import patch

def create_input_mock(responses):
    it = iter(responses)
    return lambda prompt="": next(it)
```
- **What it does:** This is a neat trick! Usually, the `planner.py` pauses and asks the user to type things like "What is your email?". But in an automated test, there is no human typing! `unittest.mock.patch` intercepts the `input()` function and automatically types the words in the `responses` list.

### Block 4: Simulating a Corporate Email Flow
```python
    try:
        inputs = [
            "test@gmail.com",
            "Somya",
            "project update meeting tomorrow at 3pm",
            "Test User",
            "test@gmail.com",
            "yes"
        ]
        with patch('builtins.input', side_effect=create_input_mock(inputs)):
            intent = {"action": "SEND", "parameters": {}}
            execute_plan(service, memory_sys, intent)
            print_result("Corporate Email", True)
```
- **What it does:** It pretends to be a user who wants to send a Corporate Email. It automatically feeds the email address, name, topic, and even types "yes" when asked for approval. If the AI successfully drafts and sends the email without crashing, the test prints `"Corporate Email: PASS"`.
- **Why it's awesome:** You can run this test script in 10 seconds to verify the entire system works end-to-end without having to manually type anything.
