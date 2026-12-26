"""Run once interactively to authorize MagicMirror's read-only Google Calendar access."""
import os
from pathlib import Path

from google.auth.transport.requests import Request
from google.oauth2.credentials import Credentials
from google_auth_oauthlib.flow import InstalledAppFlow

SCOPES = ["https://www.googleapis.com/auth/calendar.readonly"]
BASE_DIR = Path(__file__).resolve().parent
CREDENTIALS_PATH = Path(
    os.getenv("GOOGLE_CREDENTIALS_PATH", BASE_DIR / "credentials.json")
)
TOKEN_PATH = Path(os.getenv("GOOGLE_TOKEN_PATH", BASE_DIR / "tokens" / "token.json"))


def main():
    if not CREDENTIALS_PATH.is_file():
        raise FileNotFoundError(
            f"OAuth client file not found: {CREDENTIALS_PATH}. "
            "Download your Google OAuth desktop-app credentials and save them there."
        )

    creds = None
    if TOKEN_PATH.is_file():
        creds = Credentials.from_authorized_user_file(str(TOKEN_PATH), SCOPES)

    if not creds or not creds.valid:
        if creds and creds.expired and creds.refresh_token:
            creds.refresh(Request())
        else:
            flow = InstalledAppFlow.from_client_secrets_file(
                str(CREDENTIALS_PATH), SCOPES
            )
            creds = flow.run_local_server(port=0, open_browser=True)

        TOKEN_PATH.parent.mkdir(parents=True, exist_ok=True)
        TOKEN_PATH.write_text(creds.to_json(), encoding="utf-8")
    TOKEN_PATH.chmod(0o600)

    print(f"Google Calendar authorization saved to: {TOKEN_PATH}")
    print("The MagicMirror backend can now use this token without interactive login.")


if __name__ == "__main__":
    main()
