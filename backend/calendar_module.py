import os
from pathlib import Path

from google.auth.transport.requests import Request
from google.oauth2.credentials import Credentials
from googleapiclient.discovery import build

SCOPES = ["https://www.googleapis.com/auth/calendar.readonly"]
BASE_DIR = Path(__file__).resolve().parent


def get_calendar_service():
    """Build a Calendar API client from a previously authorized token.

    Interactive OAuth is deliberately not performed by the running web server.
    Run quickstart.py once during setup to create the token file.
    """
    token_path = Path(os.getenv("GOOGLE_TOKEN_PATH", BASE_DIR / "tokens" / "token.json"))
    if not token_path.is_file():
        raise RuntimeError(
            f"Google Calendar token not found at {token_path}. "
            "Run backend/quickstart.py once to authorize the calendar."
        )

    creds = Credentials.from_authorized_user_file(str(token_path), SCOPES)

    if not creds.valid:
        if creds.expired and creds.refresh_token:
            creds.refresh(Request())
            token_path.parent.mkdir(parents=True, exist_ok=True)
            temporary_path = token_path.with_suffix(token_path.suffix + ".tmp")
            temporary_path.write_text(creds.to_json(), encoding="utf-8")
            temporary_path.replace(token_path)
            token_path.chmod(0o600)
        else:
            raise RuntimeError(
                "Google Calendar token is invalid or cannot be refreshed. "
                "Run backend/quickstart.py again to re-authorize."
            )

    return build("calendar", "v3", credentials=creds, cache_discovery=False)
