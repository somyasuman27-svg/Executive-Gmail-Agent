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
        """Load memory from JSON or autonomously seed defaults if missing/empty."""
        if os.path.exists(self.filepath) and os.path.getsize(self.filepath) > 0:
            try:
                with open(self.filepath, 'r', encoding='utf-8') as f:
                    data = json.load(f)
                    if data and data.get("my_profile") and data.get("contacts"):
                        self.memory.update(data)
                        return
            except Exception as e:
                logging.error(f"Error loading memory.json: {e}")

        # If we reach here, we need to seed the memory
        self._seed_default_memory()

    def _seed_default_memory(self):
        """Seed the memory with a robust default payload."""
        logging.info("Memory: Seeding default autonomous payload...")
        self.memory["my_profile"] = {
            "name": "Executive Lead",
            "position": "Senior Manager",
            "email": "manager@enterprise.com",
            "behavior_rules": {
                "role_definition": "Senior Manager and Executive Lead",
                "tone_preference": "Highly natural, human-like, and leadership-optimized"
            }
        }
        self.memory["contacts"] = {
            "Boss": "boss@enterprise.com",
            "HR": "hr@enterprise.com",
            "Sahil": "sahil.yadav@example.com",
            "Nancy": "nancy@example.com"
        }
        self.memory["templates"] = {
            "BLUF_UPDATE": "Subject: Update\n\nBLUF: [Main Action Item]\n\nDetails:\n- Item 1\n- Item 2",
            "OOO": "I am currently out of office. Please contact HR for urgent matters."
        }
        
        # Ensure directory exists and write to disk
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
