import os
import datetime
import gspread
from google.oauth2.service_account import Credentials

SCOPES = ["https://www.googleapis.com/auth/spreadsheets"]

SERVICE_ACCOUNT_FILE = os.getenv("GOOGLE_SERVICE_ACCOUNT_FILE", "service_account.json")
SHEET_ID = os.getenv("GOOGLE_SHEET_ID", "")
SHEET_TAB_NAME = os.getenv("GOOGLE_SHEET_TAB", "Sheet1")

_client = None


def _get_client():
    global _client
    if _client is None:
        creds = Credentials.from_service_account_file(SERVICE_ACCOUNT_FILE, scopes=SCOPES)
        _client = gspread.authorize(creds)
    return _client


def log_to_sheet(sender, subject, body, category, priority, reply, message_id=""):
    if not SHEET_ID:
        print("[WARN] GOOGLE_SHEET_ID not set — skipping sheet logging")
        return

    gc = _get_client()
    sheet = gc.open_by_key(SHEET_ID).worksheet(SHEET_TAB_NAME)

    row = [
        datetime.datetime.now().isoformat(timespec="seconds"),
        sender,
        subject,
        body[:500],
        category,
        priority,
        reply,
        message_id,
    ]
    sheet.append_row(row, value_input_option="USER_ENTERED")