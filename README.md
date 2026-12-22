# AI Email Assistant

A Tkinter desktop app that turns a rough, messy draft into a polished email using Google's Gemini, then sends it through Gmail SMTP.

![Project Screenshot](images/app_preview.png)

## Features

- Write a rough draft in any tone or level of messiness
- Pick a target tone: **Polite, Firm, Concise, Apologetic, Friendly**
- Gemini rewrites the draft using a tone-specific prompt
- The polished version appears in an **editable** box, so you can tweak it before sending
- A **subject line** is suggested automatically from the email content
- Sends through Gmail SMTP with an App Password
- Clear status messages for a missing API key, network errors and Gmail errors

## Tech stack

- **Python 3** with **Tkinter** for the desktop GUI
- **smtplib** and **EmailMessage** for sending mail through Gmail SMTP
- **LangChain + Gemini** (`langchain-google-genai`) for the AI rewrite
- **python-dotenv** for loading the API key from a `.env` file

## How it works

1. You type a rough draft and click a tone button.
2. `polish_email()` builds a prompt from the draft and the tone, and sends it to Gemini.
3. `suggest_subject()` asks Gemini for a one-line subject for the result.
4. You edit the text if you want, then click **Send Email**.
5. `send_email()` connects to Gmail, starts TLS, logs in and sends the message.

The AI and email logic live in plain functions with no GUI code, so they can be tested and reused on their own. The Tkinter class only reads the form, calls those functions and shows the result.

## Getting started

### Prerequisites

- Python 3.10 or newer (Tkinter is included with most Python installs)
- A **Gemini API key** from [Google AI Studio](https://aistudio.google.com/)
- A **Gmail App Password** (16 characters). App Passwords require 2-Step Verification to be turned on for your Google account.

### Install

```bash
git clone [https://github.com/Sunaina-04/uca_2026.git](https://github.com/Sunaina-04/Email-Productivity-Suit-.git)
cd <your-repo-folder>

python -m venv venv
venv\Scripts\activate          # Windows
source venv/bin/activate       # macOS / Linux

pip install -r requirements.txt
```

### Configure

Copy `.env.example` to `.env` and add your key:

```
GOOGLE_API_KEY=your-key-here
```

### Run

```bash
python ai_email_app.py
```

## Usage

1. Enter your **Gmail address**, your **App Password** and the **recipient**.
2. Write your rough draft, for example: *"tell my professor I can't make tomorrow's office hours."*
3. Click a **tone** button and wait for the polished email and subject to appear.
4. Edit the email or subject if needed.
5. Click **Send Email**. The status bar at the bottom reports each step.

## Project structure

```
├── main_sender.py         # Tkinter app and the send_email() function
├── ai_email_assistant.py   # Gemini helpers: tones, prompts, polish_email(), suggest_subject()
├── requirements.txt        # Python dependencies
├── .env.example
├── .gitignore
└── README.md
```

## Troubleshooting

| Message | What it means |
|---|---|
| `Missing GOOGLE_API_KEY. Add it to your .env file.` | The `.env` file is missing, in the wrong folder, or the variable name is wrong. |
| `Authentication failed` | Wrong Gmail address or App Password. Enter the 16-character password **with no spaces.** |
| `AI request failed` | Network problem, invalid key or rate limit. Check your connection and key. |
| `Recipient refused` | Gmail rejected the recipient address. Check for typos. |

## Security notes

- Your Gemini key stays in `.env`, which is listed in `.gitignore` and must never be committed.
- Your Gmail App Password is typed into the app each time and is not saved to disk.
- Draft text is sent to Google's Gemini API to be rewritten, so do not paste confidential information.

## Where this is useful

- **Quick professional emails:** rough notes become a clear message in seconds
- **Student communication:** emailing professors, advisors and departments
- **Freelancer workflows:** follow-ups and client check-ins
- **Custom AI tools:** a template for wrapping any LLM in a small desktop app

## What I practiced building this

- Sending email with `smtplib`, `EmailMessage`, Gmail SMTP and App Passwords
- CSV-driven personalization with `DictReader`, `str.format()` and batch sending
- Integrating an LLM with LangChain and Gemini
- Prompt engineering: tone control, output constraints and structured prompts
- A reusable architecture: pure functions composed behind a GUI

## Future scope

- **Inbox reader (IMAP):** let Gemini summarize and draft replies to incoming emails
- **Voice input:** speak a draft, transcribe it with Whisper, then rewrite it with Gemini
- **Background threads:** keep the window responsive during network calls
- **OAuth sign-in:** replace the App Password with "Sign in with Google"

## License

This project is licensed under the MIT License. See [LICENSE](LICENSE) for details.
