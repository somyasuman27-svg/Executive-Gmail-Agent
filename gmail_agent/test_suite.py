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
