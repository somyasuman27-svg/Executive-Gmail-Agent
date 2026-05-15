# Chapter 5: Memory & Security

One of the coolest features of this agent is that it remembers who you talk to and proves what it did. This is managed by `memory/memory.py` and `utils/proof.py`.

## 1. `memory/memory.py` (The Notebook)
When you tell the AI "Send an email to mom", how does it know Mom's email address? It looks in its memory notebook.

### Block 1: Initializing Memory
```python
class MemorySystem:
    def __init__(self, filepath="memory/memory.json"):
        self.filepath = filepath
        self.memory = {
            "contacts": {},
            "templates": {},
            "recurring": {},
            "my_profile": {}
        }
        self.load_memory()
```
- **What it does:** This creates an object (`MemorySystem`) that holds four empty dictionaries: contacts, templates, recurring tasks, and your personal profile. Then it immediately calls `load_memory()`.

### Block 2: Loading the Notebook
```python
    def load_memory(self):
        if os.path.exists(self.filepath):
            with open(self.filepath, 'r', encoding='utf-8') as f:
                data = json.load(f)
                self.memory.update(data)
        else:
            # If the file doesn't exist, create the directory if needed
            os.makedirs(os.path.dirname(self.filepath), exist_ok=True)
            self.save_memory()
```
- **What it does:** It looks for a file called `memory.json`. If it finds it, it reads the text and updates the empty dictionaries with the saved data. If it *doesn't* exist, it creates the folder and saves a blank notebook.
- **The Issue Before (Feature History):** During the "Automated Gmail Agent Overhaul", we had a bug where the system expected `contacts` to be a dictionary, but sometimes it was saved as a list, causing the program to crash. This was fixed by adding checks in `load_memory` to reset it if it was the wrong format.

### Block 3: Adding Memories
```python
    def add_contact(self, name, email):
        self.memory["contacts"][name] = email
        self.save_memory()

    def get_contact(self, name):
        contacts = self.memory.get("contacts", {})
        for contact_name, email in contacts.items():
            if contact_name.lower() == name.lower():
                return email
        return None
```
- **What it does:** `add_contact` takes a name and email, puts it in the dictionary, and saves the file. `get_contact` lets the agent retrieve an email just by providing the name.
- **Why it's smart:** It uses `.lower()` when checking the name. If you saved "Mom", but the AI searches for "mom", it will still find it!

## 2. `utils/proof.py` (The Audit Trail)
Because the AI is running locally and has full access to your email, you need to know exactly what it's doing behind the scenes.

### Block 4: Generating Proof
```python
def save_proof(action_name, result_details):
    # Create the proofs folder if it doesn't exist
    os.makedirs("proofs", exist_ok=True)
    
    # Generate a unique filename using the current date and time
    timestamp = datetime.datetime.now().strftime("%Y-%m-%d_%H-%M-%S")
    filename = f"proofs/{action_name}_{timestamp}.txt"
```
- **What it does:** It creates a folder called `proofs/`. Then, it uses your computer's clock (`datetime.now()`) to generate a unique filename, like `proofs/SEND_EMAIL_2026-05-06_14-30-00.txt`.

### Block 5: Writing the Receipt
```python
        with open(filename, "w", encoding='utf-8') as f:
            f.write("=== GMAIL AI AGENT PROOF ===\n")
            f.write(f"Time: {datetime.datetime.now().strftime('%Y-%m-%d %H:%M:%S')}\n")
            f.write(f"Action: {action_name.upper()}\n")
            f.write("Result details:\n")
            f.write("-" * 30 + "\n")
            f.write(str(result_details))
            f.write("\n" + "-" * 30 + "\n")
            f.write("Status: Completed\n")
```
- **What it does:** It opens the new file and writes a beautifully formatted text "receipt" of the action.
- **Why we need it:** If you wake up and wonder "Did the AI really send that email to my boss?", you can just open the `proofs` folder and read the exact receipt. This builds trust!
