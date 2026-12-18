"""
A Tkinter desktop app for sending a single email through Gmail SMTP.
The user fills in From, App Password, To, Subject, Body, clicks Send,
and the app reports each step (connecting, authenticating, sending).
"""
import tkinter as tk
import smtplib
from email.message import EmailMessage
from tkinter import ttk
import csv
import time
import ai_email_assistant

# CONFIGURATION

SMTP_HOST = "smtp.gmail.com"
SMTP_PORT = 587
CSV_PATH = "students.csv"

# PURE EMAIL FUNCTION

def send_email(sender, password, recipient, subject, body):
    """
    Function takes user parameters and sends a request to start ttls encryption connection,
    authenticates and sends message
    send a plain text-email through Gmail SMTP. Raises on failure.
    """
    msg = EmailMessage()
    msg["From"] = sender
    msg["To"] = recipient
    msg["Subject"] = subject
    msg.set_content(body)

    with smtplib.SMTP(SMTP_HOST, SMTP_PORT) as smtp:
        smtp.starttls()
        smtp.login(sender, password)
        smtp.send_message(msg)

def personalize(template, row):
    """Fills the placeholder using csv file's row"""
    try:
        return template.format(**row)
    except KeyError as e:
        raise ValueError(f"Template references {e} but the CSV has no such column.")

# THE APP CLASS

class EmailSenderApp:
    """
        Initialize the main window, input variables and build the UI
    """
    def __init__(self, root):
        self.root = root
        self.root.title ("EmailSenderApp")
        self.root.geometry("800x900")
        self.root.minsize (200,200)

        self.from_var = tk.StringVar()
        self.password_var = tk.StringVar()
        self.to_var = tk.StringVar()
        self.subject_var = tk.StringVar()
        self.body_text = None
        self.status_var = None
        self.preview_text = None
        self.log_text = None

        self.recipients = []
        self.load_recipients()

        self.build_ui()

    def build_ui(self):
        """Form labels and layout matching the AI Email Assistant design."""
        self.root.title("AI Email Assistant")

        # Title label at the top
        title = tk.Label(self.root, text="AI EMAIL ASSISTANT", font=("Arial", 16, "bold"))
        title.pack(pady=(12, 8))

        # Top form (From, App Password,To)
        frame = tk.Frame(self.root)
        frame.pack(padx=20, pady=(0, 10), fill="x")
        frame.columnconfigure(1, weight=1)

        tk.Label(frame, text="From (Gmail):", font=("Arial", 10)).grid(
            row=0, column=0, sticky="w", padx=(0, 10), pady=4
        )
        tk.Entry(frame, textvariable=self.from_var).grid(
            row=0, column=1, sticky="ew", pady=4
        )

        tk.Label(frame, text="App Password:", font=("Arial", 10)).grid(
            row=1, column=0, sticky="w", padx=(0, 10), pady=4
        )
        ttk.Entry(frame, textvariable=self.password_var, show="\u2022").grid(
            row=1, column=1, sticky="ew", pady=4
        )

        tk.Label(frame, text="To:", font=("Arial", 10)).grid(
            row=2, column=0, sticky="w", padx=(0, 10), pady=4
        )
        ttk.Entry(frame, textvariable=self.to_var).grid(
            row=2, column=1, sticky="ew", pady=4
        )

        # Rough Draft section
        tk.Label(self.root, text="YOUR ROUGH DRAFT", font=("Arial", 10, "bold")).pack(
            anchor="w", padx=20, pady=(10, 4)
        )
        self.rough_text = tk.Text(self.root, height=4, wrap="word")
        self.rough_text.pack(fill="x", padx=20)

        # Tone buttons row
        tone_bar = tk.Frame(self.root)
        tone_bar.pack(pady=10)
        tk.Label(tone_bar, text="Tone:", font=("Arial", 10, "bold")).pack(
            side="left", padx=(0, 8)
        )
        for tone in ai_email_assistant.TONES:
            tk.Button(
                tone_bar,
                text=tone,
                width=10,
                command=lambda t=tone: self.rewrite(t),
            ).pack(side="left", padx=4)

        # Polished Email section
        tk.Label(
            self.root,
            text="POLISHED EMAIL (edit before sending)",
            font=("Arial", 10, "bold"),
        ).pack(anchor="w", padx=20, pady=(8, 4))

        subject_frame = tk.Frame(self.root)
        subject_frame.pack(fill="x", padx=20, pady=(0, 6))
        tk.Label(subject_frame, text="Subject:", font=("Arial", 10)).pack(
            side="left", padx=(0, 8)
        )
        self.subject_entry = tk.Entry(subject_frame, textvariable=self.subject_var)
        self.subject_entry.pack(side="left", fill="x", expand=True)

        self.polished_text = tk.Text(self.root, height=10, wrap="word")
        self.polished_text.pack(fill="both", expand=True, padx=20, pady=(0, 10))
        self.body_text = self.polished_text

        # Send button
        button_bar = tk.Frame(self.root)
        button_bar.pack(pady=(0, 10))
        tk.Button(
            button_bar,
            text="\U0001F4E4 SEND EMAIL",
            command=self.on_send,
            font=("Arial", 12, "bold"),
            padx=24,
            pady=6,
        ).pack()

        # Status bar
        self.status_var = tk.StringVar(value="Ready. Fill in the form and click Send.")
        tk.Label(
            self.root,
            textvariable=self.status_var,
            anchor="w",
            bd=1,
            relief="sunken",
            padx=8,
            pady=4,
        ).pack(fill="x", side="bottom")

    def refresh_preview(self):
        """Displays preview of first recipient's email"""
        if not self.recipients:
            self.preview_text.delete("1.0", "end")
            return
        first = self.recipients[0]
        try:
            subject = personalize(self.subject_var.get(), first)
            body = personalize(self.body_text.get("1.0", "end-1c"), first)
        except ValueError as e:
            self.preview_text.delete("1.0", "end")
            self.preview_text.insert("1.0", f"⚠️{e}")
            return

        preview = f"To: {first['email']}\nSubject: {subject}\n\n{body}"
        self.preview_text.delete("1.0", "end")
        self.preview_text.insert("1.0", preview)

    # Validations
    def validate(self):
        """Return an error message for the first invalid field in the form. If all is correct then send None"""
        if not self.from_var.get().strip():
            return "Please enter your Gmail address"
        if not self.password_var.get():
            return "Please enter your App Password."
        if not self.to_var.get().strip():
            return "Please enter a recipient."
        if not self.subject_var.get().strip():
            return "Please enter a subject."
        body = self.body_text.get("1.0", "end-1c").strip()
        if not body:
            return "Please enter a message body."
        return None

    def set_status(self, message):
        """Update the status bar AND forcefully repaint the GUI immediately"""
        self.status_var.set(message)
        self.root.update_idletasks()

    # Actions
    def on_send(self):
        """Validates and sends the email with updates"""
        # 1. Validate
        error = self.validate()
        if error :
            self.set_status(f"\u2717 {error}")
            return
        sender = self.from_var.get().strip()
        password = self.password_var.get()
        recipient = self.to_var.get().strip()
        subject = self.subject_var.get().strip()
        body = self.body_text.get("1.0", "end-1c").strip()

        # 2. Try sending the mail, with step-by-step updates
        try:
            self.set_status(f"Connecting to {SMTP_HOST}...")
            self.set_status("Authenticating and sending...")

            send_email(sender, password, recipient, subject, body)
            self.set_status(f"\u2713 Email sent to {recipient}")

        except smtplib.SMTPAuthenticationError:
            self.set_status("\u2717 Authentication failed: Check your Gmail address and App Password.(Reminder: No spaces.)")
        except smtplib.SMTPRecipientsRefused as e:
            self.set_status(f"\u2717 Recipient refused: {e} ")
        except smtplib.SMTPException as e:
            self.set_status(f"\u2717 Send failed: {e}")
        except Exception as e:
            self.set_status(f"\u2717 Error: {e}")

    def on_clear(self):
        """Reset every field"""
        self.from_var.set("")
        self.password_var.set("")
        self.to_var.set("")
        self.subject_var.set("")
        self.body_text.delete("1.0", "end")
        self.set_status("Form cleared.")

    def send_all(self):
        """Send personalized email to every recipient in self.recipient, one by one.

         Writes one log line per recipient, and ends with a sent/failed count.
         """
        sender= self.from_var.get().strip()
        password = self.password_var.get()
        subject_template = self.subject_var.get()
        body_template = self.body_text.get("1.0", "end-1c")

        successes = 0
        failures = 0
        total = len(self.recipients)

        self.log(f"Sending to {total} recipients...")

        for i, row in enumerate(self.recipients, 1):
            recipient = row.get("email", "").strip()

            try:
                subject = personalize(subject_template, row)
                body = personalize(body_template, row)
                send_email(sender, password, recipient, subject, body)
                self.log(f" [{i}/{total}] {recipient:<30} -> ✓ sent")
                successes += 1
            except Exception as e:
                self.log(f" [{i}/{total}] {recipient:<30} -> ✗ {e}")
                failures += 1

            time.sleep(1)
        self.log(f"\nDone. {successes} sent, {failures} failed.")

    def load_recipients(self):
        """Loads header and values from csv file"""
        try:
            with open(CSV_PATH, encoding="utf-8-sig", newline ="") as f:
                reader = csv.DictReader(f)
                self.fieldnames = reader.fieldnames
                self.recipients = list(reader)
        except OSError as e:
            print(f"File not found, error : {e}")

    def log(self, message):
        """Catches the message and sends log to the log_text field"""
        self.log_text.insert("end", message + "\n")
        self.log_text.see("end")
        self.root.update_idletasks()

    def rewrite(self, tone_name):
        """Rewrite the rough draft in the chosen tone and suggest a subject."""
        draft = self.rough_text.get("1.0", "end-1c").strip()
        if not draft:
            self.set_status("\u2717 Please write a rough draft first.")
            return
        self.set_status("✨ Thinking...")
        try:
            llm = ai_email_assistant.get_llm()
            polished = ai_email_assistant.polish_email(llm, draft, tone_name)
            subject = ai_email_assistant.suggest_subject(llm, polished)
        except ValueError as e:
            self.set_status(f"\u2717 {e}")
            return
        except Exception as e:
            self.set_status(f"\u2717 AI request failed: {e}")
            return
        self.polished_text.delete("1.0", "end")
        self.polished_text.insert("1.0", polished)
        self.subject_var.set(subject)
        self.set_status(f"\u2713 Rewritten in a {tone_name} tone. Edit it, then send.")

# MAIN
def main():
    """ starts the main application loop"""
    root = tk.Tk()
    EmailSenderApp(root)
    root.mainloop()

if __name__ == "__main__":
    main()