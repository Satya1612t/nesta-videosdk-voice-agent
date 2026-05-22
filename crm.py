# crm.py
import os
import gspread
from google.oauth2.service_account import Credentials
from datetime import datetime
from dotenv import load_dotenv
load_dotenv()

GOOGLE_SHEET_ID = os.getenv("GOOGLE_SHEET_ID")


def _get_results_sheet():
    creds = Credentials.from_service_account_file(
        "service_account.json",
        scopes=["https://www.googleapis.com/auth/spreadsheets"]
    )
    gc = gspread.authorize(creds)
    wb = gc.open_by_key(GOOGLE_SHEET_ID)
    try:
        return wb.worksheet("Results")
    except gspread.WorksheetNotFound:
        ws = wb.add_worksheet("Results", rows=1000, cols=15)
        ws.append_row([
            "Phone","Name","Language","Interest Score","Budget",
            "Location","BHK","Timeline","Interior","Outcome",
            "Follow Up","Notes","Called At","Call Duration (sec)"
        ])
        return ws

def save_result(phone: str, summary: dict, call_duration_sec: int = 0):
    ws = _get_results_sheet()
    ws.append_row([
        phone,
        summary.get("lead_name",""),
        summary.get("language_used",""),
        summary.get("interest_score",""),
        summary.get("budget",""),
        summary.get("preferred_location",""),
        summary.get("bhk",""),
        summary.get("timeline",""),
        str(summary.get("interior_interest","")),
        summary.get("outcome",""),
        summary.get("follow_up_date",""),
        summary.get("notes",""),
        datetime.now().strftime("%Y-%m-%d %H:%M"),
        call_duration_sec,
    ])

def get_leads() -> list[dict]:
    creds = Credentials.from_service_account_file(
        "service_account.json",
        scopes=["https://www.googleapis.com/auth/spreadsheets"]
    )
    gc = gspread.authorize(creds)
    ws = gc.open_by_key(GOOGLE_SHEET_ID).worksheet("Leads")
    return [r for r in ws.get_all_records() if r.get("status","").lower() != "called"]