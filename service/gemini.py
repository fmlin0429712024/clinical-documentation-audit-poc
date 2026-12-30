"""One question to Gemini on Google Cloud. Signs in as you (gcloud) or as the service. No API key."""
import json
import os
import sys

from google import genai
from google.auth.exceptions import GoogleAuthError
from google.genai import errors, types

MODEL = os.environ.get("GEMINI_MODEL", "gemini-3.8-flash")
FAILURES = (GoogleAuthError, errors.APIError)  # not signed in, or Google refused
# Busy or briefly down: wait and try again, three times at most. After that the audit stops.
RETRY = types.HttpRetryOptions(attempts=3, initial_delay=2, http_status_codes=[429, 500, 502, 503, 504])


def connect(model: str = MODEL):
    """Returns ask(system, content, schema) -> dict. The caller never sees that it is Gemini."""
    if not os.environ.get("GOOGLE_CLOUD_PROJECT"):
        sys.exit("Set GOOGLE_CLOUD_PROJECT to your Google Cloud project id.")
    client = genai.Client(enterprise=True, project=os.environ["GOOGLE_CLOUD_PROJECT"],
                          location=os.environ.get("GOOGLE_CLOUD_LOCATION", "global"),
                          http_options=types.HttpOptions(timeout=120_000, retry_options=RETRY))

    def ask(system: str, content: dict, schema: dict) -> dict:
        reply = client.models.generate_content(
            model=model, contents=json.dumps(content, ensure_ascii=False),
            config=types.GenerateContentConfig(system_instruction=system, response_mime_type="application/json",
                                               response_json_schema=schema))
        try:
            return json.loads(reply.text or "")
        except ValueError:
            return {}
    return ask
