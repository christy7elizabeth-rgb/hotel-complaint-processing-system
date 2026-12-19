import os
import json
import time
from types import SimpleNamespace
from dotenv import load_dotenv
from src.schemas import ComplaintData
from src.business_rules import determine_escalation
from src.providers import AIProvider, ProviderError
from src.providers.gemini import GeminiProvider
from src.providers.openai_provider import OpenAIProvider
from src.providers.anthropic_provider import AnthropicProvider
from src.providers.grok_provider import GrokProvider
from src.providers.deepseek_provider import DeepSeekProvider

load_dotenv()

PROVIDER_MAP = {
    "gemini": GeminiProvider,
    "openai": OpenAIProvider,
    "anthropic": AnthropicProvider,
    "grok": GrokProvider,
    "deepseek": DeepSeekProvider,
}


def get_provider() -> AIProvider:
    provider_name = (os.getenv("AI_PROVIDER") or "gemini").strip().lower()
    if provider_name not in PROVIDER_MAP:
        raise ValueError(f"Unsupported AI provider: {provider_name}")

    api_key = os.getenv("AI_API_KEY")
    if not api_key and provider_name == "gemini":
        api_key = os.getenv("GEMINI_API_KEY")
    if not api_key or not api_key.strip():
        raise ValueError(f"Missing API key for provider: {provider_name}")

    model = os.getenv("AI_MODEL")
    if not model and provider_name == "gemini":
        model = "gemini-3.5-flash-lite"
    if not model or not model.strip():
        raise ValueError(f"Missing AI_MODEL for provider: {provider_name}")

    provider_cls = PROVIDER_MAP[provider_name]
    return provider_cls(api_key=api_key.strip(), model=model.strip())


def generate_ai_response(prompt: str):
    max_attempts = 3
    provider = get_provider()

    for attempt in range(max_attempts):
        time.sleep(4.2)

        try:
            response_text = provider.generate_text(prompt)
            return SimpleNamespace(text=response_text)

        except ProviderError as error:
            if not error.retryable:
                raise

            if attempt == max_attempts - 1:
                raise

            wait_time = 5 * (2 ** attempt)
            print(
                f"Temporary API error ({error.status_code}). "
                f"Retrying in {wait_time} seconds..."
            )
            time.sleep(wait_time)


def extract_complaint_data(complaint_text: str):
    prompt = f"""
    Extract the following information from this hotel complaint:

    - name
    - email
    - category
    - escalation
    - status

    Rules:
    - Category must be Maintenance, Housekeeping,
      Food & Beverage, Front Office, or Other.
    - Escalation must be true or false.
    - Status must be Open, In Progress, or Resolved.
    - Do not invent missing information.
    - Return only valid JSON.

    Complaint:
    {complaint_text}
    """

    response = generate_ai_response(prompt)

    if not response.text or not response.text.strip():
        raise ValueError("AI provider returned an empty response")

    data = json.loads(response.text)

    # Override the AI's escalation decision
    data["escalation"] = determine_escalation(complaint_text)

    validated_data = ComplaintData.model_validate(data)
    return validated_data


def generate_customer_reply(complaint_text: str, complaint: ComplaintData):
    prompt = f"""
    You are a professional hotel customer relations representative.

    Write a polite and empathetic email reply to this guest.

    Guest name: {complaint.name}
    Complaint category: {complaint.category}

    Original complaint:
    {complaint_text}

    Rules:
    - Acknowledge the guest's concern.
    - Apologize where appropriate.
    - Use professional and empathetic language.
    - Never claim that staff have been contacted or action has been taken.
    - Never say the complaint has been recorded, documented, forwarded, or investigated.
    - Never promise a follow-up or resolution unless explicitly stated.
    - Do not imply that any internal process has started.
    - Do not promise refunds, compensation, or resolutions.
    - Keep the email concise.
    - Never use placeholders such as [Hotel Name], [Manager Name], or [Staff Name].
    - Do not invent the hotel's name or employee identities.
    - Sign off using "Guest Relations Team" or "Hotel Management".
    - Return only the email draft.
    """

    response = generate_ai_response(prompt)

    if not response.text or not response.text.strip():
        raise ValueError("AI provider returned an empty response")

    return response.text.strip()


def generate_case_summary(complaint_text: str, complaint: ComplaintData):
    prompt = f"""
    You are preparing an internal hotel complaint report for management.

    Guest: {complaint.name}
    Category: {complaint.category}
    Escalation required: {complaint.escalation}
    Status: {complaint.status}

    Original complaint:
    {complaint_text}

    Create a concise internal summary containing:
    1. Complaint overview
    2. Guest's main concern
    3. Required action
    4. Priority level

    Rules:
    - Use only information from the complaint.
    - Clearly distinguish reported facts from recommended actions.
    - Never describe a recommended action as completed.
    - Never claim staff have been contacted or action has been taken unless explicitly stated.
    - Clearly identify urgent safety concerns.
    - Keep it concise and professional.
    - Return only the summary.
    """

    response = generate_ai_response(prompt)

    if not response.text or not response.text.strip():
        raise ValueError("AI provider returned an empty response")

    return response.text.strip()
