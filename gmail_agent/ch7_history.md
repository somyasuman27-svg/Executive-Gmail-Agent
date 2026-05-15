# Chapter 7: Project History & Major Bug Fixes

A project is never perfect on the first try! Over time, the Gmail AI Agent has undergone several massive overhauls and squashed some critical bugs. Understanding *what went wrong in the past* is the best way for a beginner to understand why the code looks the way it does today.

## 1. The Migration from Gemini to Ollama
**The Issue Before:** In early versions of this project, the agent relied entirely on the **Google Gemini API** (`gemini_handler.py`). This meant that every time you asked the AI to summarize an email or draft a reply, your personal text was sent to Google's servers over the internet.
**The Fix:** Privacy is paramount when dealing with emails. During the "Documenting Gmail Assistant Structure" session, the entire codebase was ripped out and rebuilt to use **Ollama** running the `qwen3:latest` model locally. Because the AI model now runs directly on your computer's hardware, your personal emails and drafts never leave your device (except when communicating directly with the official Gmail API).

## 2. The Infamous "Infinite Loop" Retry Bug
**The Issue Before:** AI models can sometimes be slow to respond or fail due to server load. To handle this, the original `gemini_handler.py` had a function called `_call_with_retry`. The bug? It used *recursion* (a function calling itself) incorrectly. If the API returned a 503 error, the function called itself to try again, which called itself again, creating an infinite loop that eventually crashed Python with a "Maximum Recursion Depth Exceeded" error.
**The Fix:** During the "Fixing Gemini API Retry Logic" session, the recursive function was completely rewritten into a safe, simple `for loop` that tries exactly 3 times with a forced `time.sleep()` delay. When the project migrated to Ollama, this robust loop architecture was kept and implemented as `_call_ollama_with_retry` in `agent/brain.py`.

## 3. The "Automated Gmail Agent Overhaul"
**The Issue Before:** Originally, the user typed a command, and the AI was entirely responsible for figuring out what to do. Unfortunately, the AI sometimes hallucinated. It would recognize the action as "SEND_EMAIL" but fail to extract the "parameters" (like the recipient's email address), causing the system to crash because `sender.py` received empty data. Furthermore, there was no way to prove what the AI had done while you weren't looking.
**The Fix:** This led to a massive architectural overhaul:
- **Strict Command Recognition:** The fuzzy-matching logic dictionary (`COMMANDS`) was added to `main.py` so the system instantly knows the intent without relying on the AI.
- **Interactive Drafting Loop:** Instead of blindly sending emails, `planner.py` was updated to ask for the user's explicit permission (`yes/no`) and allow for interactive rewriting.
- **Proof of Action System:** The `utils/proof.py` script was added to generate un-editable, timestamped `.txt` receipts every time the AI modifies the inbox, adding a crucial layer of accountability.

## 4. The Memory Corruption Bug
**The Issue Before:** The agent saves contacts in `memory.json`. If a user accidentally saved the contacts as a list (`['Mom', 'Dad']`) instead of a dictionary (`{'Mom': 'mom@email.com'}`), the `load_memory()` function would crash the next time it started.
**The Fix:** In `memory/memory.py`, checks were added using `isinstance()` to detect if the data was corrupted (e.g., a list instead of a dict). If it is corrupted, the system safely resets that specific memory bank to an empty dictionary `{}` instead of crashing the entire startup process.
