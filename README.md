# 🤖 Executive Gmail AI Agent

![Python 3.10+](https://img.shields.io/badge/Python-3.10+-blue?logo=python&logoColor=white)
![Ollama Powered](https://img.shields.io/badge/Ollama-Powered-orange?logo=ollama&logoColor=white)
![Local AI - No Cloud](https://img.shields.io/badge/Local%20AI-No%20Cloud-success?logo=serverless&logoColor=white)
![Gmail API](https://img.shields.io/badge/Gmail-API-red?logo=gmail&logoColor=white)
![Open Source](https://img.shields.io/badge/Open-Source-brightgreen?logo=open-source&logoColor=white)

## 🌟 Overview
A powerful locally-run AI Gmail assistant that understands plain English commands, reads your inbox intelligently, writes human-like emails, and manages your Gmail completely - all without sending your data to any cloud AI service.

---

## 🛡️ What Makes This Different?
Unlike standard AI assistants, this agent is built with a **Privacy-First** philosophy:
- **100% Local Execution:** Powered by Ollama on your own hardware.
- **Zero Cloud Leakage:** No data is ever sent to OpenAI, Google AI, or any third-party LLM providers.
- **Zero API Costs:** No subscription fees or per-token costs.
- **Offline Intelligence:** AI features work entirely offline once the model is downloaded.
- **Data Sovereignty:** Your emails, contacts, and preferences stay private on your machine.

---

## ✨ Features List
- 📧 **Intelligent Summarization:** Read and summarize complex email threads in seconds.
- ✍️ **Human-Like Composition:** Write emails in any style: *Corporate, Friendly, Celebration, Follow-up, Document sharing.*
- 🏷️ **Label Management:** Create, apply, and manage Gmail labels via natural language.
- 🔍 **Natural Language Search:** Find exactly what you need without complex search queries.
- 📁 **Draft Mastery:** Save, refine, and manage email drafts effortlessly.
- 🗑️ **Inbox Cleanup:** Delete emails and clear out spam with simple commands.
- 🧠 **Persistent Memory:** A local system that remembers your contacts and personal preferences.
- 🤖 **Smart Startup:** Automatically scans your inbox on launch to show what needs your immediate attention.
- 📸 **Action Proofs:** Saves a local audit receipt of every action taken for transparency.
- 🔄 **Background Daemon:** Monitors your inbox in the background for real-time updates.
- 👤 **Personalized Profile:** Automatically injects your name, position, company, and signature.

---

## 💬 Demo Example
**Agent:** Good morning! You have 8 unread emails.
- 3 from your manager about project deadline.
- 2 LinkedIn job alerts.
What would you like to do?

**You:** *write email to manager about project update*

**Agent:** Drafting professional email to your manager...

> **To:** manager@company.com  
> **Subject:** Project Update - Status Report  
>
> Hi [Manager Name],
>
> Wanted to give you a quick update on the project. [Content based on context fetched from previous emails]
>
> Best regards,  
> **Somay Suman** | QA Engineer  
> **Company Name** | +1-XXX-XXX-XXXX  

**Agent:** Send this email? (yes/no):  
**You:** *yes*  
**Agent:** Email sent successfully. Proof saved.

---

## 🛠️ Tech Stack

| Technology | Purpose | Why Chosen |
| :--- | :--- | :--- |
| **Python 3.10+** | Core language | Simple, powerful, and extensive library support. |
| **Ollama** | Local AI engine | Free, fast, and allows for total data privacy. |
| **qwen3:latest** | AI model | High reasoning capabilities with efficient local performance. |
| **Gmail API** | Gmail control | Official, secure, and reliable integration. |
| **OAuth2** | Authentication | Industry standard for secure user authorization. |
| **JSON Memory** | Data storage | Lightweight, human-readable, and fast local access. |

---

## 📂 Project Structure

```text
Executive-Gmail-Agent/
├── main.py              # Entry point and command recognition
├── agent/
│   ├── brain.py         # Ollama AI integration and email writing
│   ├── planner.py       # Executes actions based on AI decisions
│   └── daemon.py        # Background inbox monitoring
├── gmail/
│   ├── auth.py          # Gmail OAuth2 authentication
│   ├── reader.py        # Read and fetch emails
│   ├── sender.py        # Compose and send emails
│   ├── labels.py        # Label management
│   ├── search.py        # Email search functionality
│   ├── drafts.py        # Draft management
│   └── deleter.py       # Email deletion
├── memory/
│   └── memory.py        # Persistent contact and profile storage
├── utils/
│   └── proof.py         # Action proof logging system
├── tests/
│   ├── test_email_flow.py  # End-to-end email tests
│   └── test_suite.py       # Ollama integration tests
├── requirements.txt     # Python dependencies
└── README.md            # Project documentation
```

---

## 🚀 Setup Instructions

### Prerequisites
- Python 3.10 or higher.
- [Ollama](https://ollama.com/) installed and running.
- A Google Cloud Console account.

### Step 1: Clone the Repository
```bash
git clone https://github.com/somyasuman27-svg/Executive-Gmail-Agent.git
cd Executive-Gmail-Agent
```

### Step 2: Install Dependencies
```bash
pip install -r requirements.txt
```

### Step 3: Setup Ollama
Ensure Ollama is running, then pull the required model:
```bash
ollama pull qwen3:latest
ollama serve
```

### Step 4: Configure Gmail API
1. Go to [console.cloud.google.com](https://console.cloud.google.com/).
2. Create a new project.
3. Enable the **Gmail API**.
4. Create **OAuth2 credentials** (Desktop App).
5. Download the JSON file, rename it to `credentials.json`, and place it in the project root.

### Step 5: Run the Agent
```bash
python main.py
```
*On first run, the agent will prompt you to set up your local profile (Name, Position, Company, etc.) to personalize your signatures.*

---

## 💡 How To Use

### 📖 Reading & Searching
- `"show my unread emails"`
- `"read emails from boss"`
- `"search emails from HR about payroll"`

### ✍️ Writing & Sending
- `"write email to manager about project update"`
- `"send email to john about meeting tomorrow"`
- `"write a friendly birthday email to Sarah"`

### 🏷️ Managing Labels
- `"create label called URGENT"`
- `"add label WORK to emails from boss@company.com"`

### 🧠 Local Memory
- `"remember that John's email is john@company.com"`
- `"save contact Sarah sarah@company.com"`

---

## 🏗️ Architecture

```text
       User Input (Natural Language)
                  ↓
       Command Recognition (main.py)
                  ↓
    Intent Understanding (brain.py + Ollama)
                  ↓
       Action Planning (planner.py)
                  ↓
         Gmail API Execution
                  ↓
      Proof Saved + User Confirmation
```

---

## 🧪 Testing
The project includes a robust testing suite to ensure reliability:

**Run Ollama Integration Tests:**
```bash
python test_suite.py
```

**Run Full Email Flow Tests:**
```bash
python test_email_flow.py
```

**Coverage Includes:**
- Ollama connection stability and response quality.
- Complete lifecycle of all 7 Gmail core features.
- Multi-style email generation.
- Persistent memory integrity.
- Stress testing (10+ rapid successive calls).

---

## 🔒 Privacy & Security
- **Local First:** All AI reasoning happens on your CPU/GPU.
- **Secure Auth:** Uses standard Google OAuth2 flow; tokens are stored locally and encrypted.
- **No Telemetry:** No usage data or email content is collected.
- **Excluded Files:** Sensitive files like `token.json` and `credentials.json` are strictly ignored by Git.

---

## 🗺️ Future Roadmap
- [ ] **Web Interface:** Dashboard for browser-based management.
- [ ] **Multi-User:** Isolated sessions for different Gmail accounts.
- [ ] **Voice Commands:** Hands-free interaction.
- [ ] **Calendar Sync:** Automate meeting scheduling based on email content.
- [ ] **Attachment Handling:** Intelligent parsing of PDFs and Docs.

---

## 👨‍💻 About the Developer
**Somay Suman**  
*QA Engineer and Automation Developer*  
Specializing in building AI-powered testing frameworks and autonomous automation tools.

🔗 [Connect on LinkedIn](https://www.linkedin.com/in/somay-suman-bba036211)

---

## 📄 License
This project is licensed under the **MIT License** - see the LICENSE file for details.
