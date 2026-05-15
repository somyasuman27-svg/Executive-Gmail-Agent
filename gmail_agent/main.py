import sys
import logging
from gmail.auth import authenticate_gmail
from memory.memory import MemorySystem
from agent.brain import understand_intent
from agent.planner import execute_plan




# Configure basic logging to catch errors without crashing
logging.basicConfig(filename='agent_errors.log', level=logging.ERROR, 
                    format='%(asctime)s - %(levelname)s - %(message)s')

def print_welcome():
    """Show the starting screen to the user."""
    print("=" * 50)
    print("🤖 GMAIL AI AGENT (Ollama powered)")
    print("=" * 50)
    print("Type your command in plain English.")
    print("Type 'exit' or 'quit' to close the agent.")
    print("-" * 50)

def main():
    """Main loop for the Gmail AI Agent."""
    print("Starting up the agent...")
    
    # 1. Load memory
    memory_sys = MemorySystem()
    print("Memory loaded.")
    
    # 2. Authenticate Gmail
    service = authenticate_gmail()
    if not service:
        print("Failed to authenticate with Gmail. Please check your credentials.json and run again.")
        sys.exit(1)
    print("Gmail authenticated successfully.")
    
    print_welcome()
    
    # 3. Main conversation loop
    while True:
        try:
            user_input = input("\nYou: ").strip()
            
            if user_input.lower() in ['exit', 'quit']:
                print("Goodbye!")
                break
                
            if not user_input:
                continue
                
            # ROUTE RAW TEXT TO LLM
            print("Thinking...")
            intent_dict = understand_intent(user_input, memory_sys.get_all_memory())
            
            if intent_dict:
                execute_plan(service, memory_sys, intent_dict)
            else:
                print("I'm sorry, I didn't quite understand that. Could you try rephrasing?")
            
        except KeyboardInterrupt:
            print("\nGoodbye!")
            break
        except Exception as e:
            # Never crash completely
            logging.error(f"Unexpected error in main loop: {e}")
            print("\nOops! Something went wrong. Check agent_errors.log. Let's try another command.")

if __name__ == "__main__":
    main()
