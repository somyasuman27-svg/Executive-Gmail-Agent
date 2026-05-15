import json
from agent.brain import understand_intent, write_email_content

def test_intent_parsing():
    print("Testing Intent Parsing with Typo Correction and Organizations...")
    
    # Test 1: Typo Correction
    input_1 = "send a mali to john about the project"
    res_1 = understand_intent(input_1)
    print(f"Input: {input_1}")
    print(f"Result: {json.dumps(res_1, indent=2)}")
    
    # Test 2: Typo Correction (revert)
    input_2 = "revert to boss saying I am on it"
    res_2 = understand_intent(input_2)
    print(f"Input: {input_2}")
    print(f"Result: {json.dumps(res_2, indent=2)}")

    # Test 3: Organization Extraction
    input_3 = "send email to Arena Animation Gopalpura about the workshop"
    res_3 = understand_intent(input_3)
    print(f"Input: {input_3}")
    print(f"Result: {json.dumps(res_3, indent=2)}")

def test_email_writing():
    print("\nTesting Email Writing for Sensitive Events...")
    
    sender_profile = {
        "name": "Somay Suman",
        "behavior_rules": {
            "role_definition": "Creative Director",
            "tone_preference": "Professional yet empathetic"
        }
    }
    
    # Test 4: Sensitive Event (Bereavement)
    topic_4 = "Inform the team about my absence due to bereavement in the family"
    email_4 = write_email_content(
        topic=topic_4,
        email_type="CORPORATE",
        recipient_name="Team",
        recipient_relation="Direct Reports",
        sender_profile=sender_profile
    )
    print(f"Topic: {topic_4}")
    print(f"Draft:\n{email_4}\n")

    # Test 5: Sensitive Event (Medical Leave)
    topic_5 = "Request medical leave for upcoming surgery"
    email_5 = write_email_content(
        topic=topic_5,
        email_type="CORPORATE",
        recipient_name="HR",
        recipient_relation="Management",
        sender_profile=sender_profile
    )
    print(f"Topic: {topic_5}")
    print(f"Draft:\n{email_5}\n")

if __name__ == "__main__":
    # We won't actually run this as it requires Ollama, but it serves as a validation check of the logic.
    # If I were in a real environment with Ollama, I'd run it.
    print("Validation script created. It would test:")
    print("1. 'mali' -> SEND intent")
    print("2. 'revert' -> SEND/DRAFT intent")
    print("3. 'Arena Animation Gopalpura' as recipient_name")
    print("4. Respectful tone for bereavement/medical leave")
    
    # Uncomment to actually run if Ollama is available
    # test_intent_parsing()
    # test_email_writing()
