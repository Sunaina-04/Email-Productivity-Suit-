"""This module handles user authentication and call to gemini api for body and subject rewriting."""
import os
from dotenv import load_dotenv
from langchain_google_genai import ChatGoogleGenerativeAI



load_dotenv()
API_KEY = os.getenv("GOOGLE_API_KEY")
MODEL = "gemini-3.1-flash-lite"
TEMPERATURE = 0.4

TONES = {
    "Polite": "warm, respectful, hedged where appropriate",
    "Firm": "direct and assertive, but not aggressive; clear next steps",
    "Concise": "as short as possible while staying complete; no filler words",
    "Apologetic": "genuinely apologetic, takes ownership, offers to make it right",
    "Friendly": "warm and conversational; appropriate for someone you know well",
    }

PROMPT_TEMPLATE = """You are an expert email writer. The user has a rough \
draft of an email they want to send. Rewrite it as a polished, well-structured \
email in a {tone} tone.

                Rules:
                - Output ONLY the email body. No preamble, no commentary, no markdown.
                - Do not include a subject line - the user handles that separately.
                - Keep it appropriately brief; do not pad with filler.
                - Preserve every concrete detail from the rough draft.
                - Sign off appropriately for the tone.

                Tone: {tone}

                Rough draft:
                {rough_draft}

                Polished email:"""

SUBJECT_PROMPT = """Suggest a concise email subject line for this email body\
                    Reply with ONLY the subject line - no quotes, no preamble.

                    Email body: 
                    {body}

                    Subject line :"""

def get_llm():
    """Build gemini client.
        Raises ValueError if the API key is missing.
    """

    if not API_KEY:
        raise ValueError("Missing Google API key. Add it to you .env file.")
    return ChatGoogleGenerativeAI(
    model = MODEL,
    google_api_key=API_KEY,
    temperature = TEMPERATURE,
    )

def polish_email(llm, user_text, tone_name):
    """
    :param llm:
    :param rough_draft:
    :param tone_name:
    :return: rough draft rewritten in chosen tone.
    """
    prompt = PROMPT_TEMPLATE.format(
        tone=f"{tone_name} ({TONES[tone_name]})",
        rough_draft=user_text,
    )
    response = llm.invoke(prompt)
    return response.text.strip()


def suggest_subject (llm, body):
    """
    :param llm:
    :param body:
    :return: returns a one line subject for email body.
    """
    response = llm.invoke(SUBJECT_PROMPT.format(body=body))
    # return response.content.strip()
    # response.content — the actual text
    return response.text.strip()