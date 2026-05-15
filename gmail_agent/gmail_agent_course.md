# Introduction to the Gmail AI Agent
## A Beginner's Guide to Building Your Own AI Assistant

Welcome! This guide will teach you, step-by-step, how the **Gmail AI Agent** works. By the end of this document, you'll understand how a Python program can use Artificial Intelligence (AI) to read, write, and manage your emails automatically!

---

## 1. What is the Gmail AI Agent?
The Gmail AI Agent is a "smart assistant" that runs on your computer. It connects to your Gmail account using the **Gmail API** (a way for programs to talk to Gmail) and uses an AI model called **Ollama (Qwen3)** to understand your instructions and write emails for you.

Imagine having a secretary who reads your mind (through text commands), drafts emails, saves them, and even cleans up your inbox. That's what this project does!

---

## 2. Project Structure: How is it Organized?
When building a large project, developers split the code into different folders to keep things organized. Here is the structure of our project:

```text
gmail_agent/
│
├── main.py                <-- The starting point (Entry file)
├── .env                   <-- Secret settings (like passwords)
├── requirements.txt       <-- List of installed Python libraries
│
├── agent/                 <-- The AI Brain
│   ├── brain.py
│   └── planner.py
│
├── gmail/                 <-- The Hands (Connects to Gmail)
│   ├── auth.py
│   ├── reader.py
│   ├── sender.py
│   └── ...
│
├── memory/                <-- The Notebook
│   └── memory.py
│
└── utils/                 <-- Helpful Tools
    └── proof.py
```

Let's dive into each part!

---

## 3. The Entry Point: `main.py`
Think of `main.py` as the **Manager** of the project. When you run the program, this is the file that gets executed first. 

**What it does:**
- It wakes up the AI (`brain.py`).
- It connects to your Gmail (`auth.py`).
- It asks you: *"What do you want to do today?"*
- It listens to your commands (e.g., "Draft an email to John saying hello") and passes them to the AI to figure out the next steps.

---

## 4. The AI Brain: `agent/` Folder
This folder contains the actual "intelligence" of the assistant.

### `brain.py`
This script talks to **Ollama**, which is the AI engine running locally on your computer. When you give a command, `brain.py` sends that text to the AI model (`Qwen3`). The AI reads your command and decides if it needs to read an email, draft an email, or search for something.

### `planner.py`
Once the AI knows *what* to do, `planner.py` creates a **Step-by-Step Plan**. For example, if you say "Reply to the last email from Mom," the planner creates these steps:
1. Search for the last email from Mom.
2. Read the email content.
3. Draft a reply using the AI.
4. Save the reply as a draft in Gmail.

---

## 5. The Hands: `gmail/` Folder
The AI can think, but it can't actually touch your Gmail without these tools. This folder contains code that directly interacts with Google's servers.

- **`auth.py`**: This is the security guard. It logs into your Gmail account safely using a `credentials.json` file. It asks for your permission the first time it runs.
- **`reader.py`**: This script opens emails and reads the text inside them.
- **`sender.py`**: This script takes an email draft and clicks the "Send" button.
- **`drafts.py`**: This saves an email so you can review it later before sending.
- **`filters.py` & `labels.py`**: These organize your inbox by moving emails to specific folders (like "Work" or "Spam").
- **`search.py`**: This uses Gmail's search bar to find specific emails.
- **`deleter.py`**: This moves emails to the trash.

---

## 6. The Notebook: `memory/memory.py`
Just like humans, AI needs to remember things. `memory.py` is the assistant's notepad.
- **Short-term Memory**: It remembers what you talked about a few minutes ago. (e.g., "Send an email to John." ... "Actually, make it to Sarah instead.")
- **Long-term Memory**: It saves important facts for the future.

---

## 7. Helpful Tools: `utils/proof.py`
When an AI does something automatically, you want to make sure it actually did it! `proof.py` takes notes of every action. If it sends an email, it creates a log saying: *"Sent email to Sarah at 2:00 PM."* This is called **Proof of Action**, ensuring the AI doesn't do things secretly behind your back.

---

## 8. Testing: `test_suite.py`
Before giving an AI the power to send emails, developers write tests to make sure it won't send an angry email to the boss by mistake! 
`test_suite.py` and `test_email_flow.py` are fake scenarios. They pretend to give the AI commands and check if the AI does exactly what it's supposed to do. If the AI passes the test, it's ready to use!

---

## Summary
You just learned the architecture of a real-world AI application! 
1. **`main.py`** gets your command.
2. **`brain.py`** and **`planner.py`** figure out what to do.
3. **`gmail/`** executes the actions on your inbox.
4. **`memory.py`** remembers the context.
5. **`proof.py`** logs what happened.

Keep practicing, and soon you'll be writing your own AI agents!
