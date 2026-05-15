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
