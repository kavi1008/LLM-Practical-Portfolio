"""Google Calendar OAuth setup, schedule lookup, and approved event creation."""

import sys
from datetime import date, datetime, time, timedelta
from pathlib import Path
from uuid import uuid4
from zoneinfo import ZoneInfo

ROOT = Path(__file__).resolve().parent
SCOPES = ["https://www.googleapis.com/auth/calendar.events"]
ZONE = ZoneInfo("Asia/Colombo")
CREDENTIALS = ROOT / "credentials.json"
TOKEN = ROOT / "token.json"


def calendar_service(*, authorize=False):
    from google.auth.transport.requests import Request
    from google.oauth2.credentials import Credentials
    from google_auth_oauthlib.flow import InstalledAppFlow
    from googleapiclient.discovery import build

    credentials = Credentials.from_authorized_user_file(str(TOKEN), SCOPES) if TOKEN.is_file() else None
    if credentials and credentials.expired and credentials.refresh_token:
        credentials.refresh(Request())
    if not credentials or not credentials.valid:
        if not authorize or not CREDENTIALS.is_file():
            raise ValueError("Place your Desktop OAuth credentials.json in Lab 6 other/ and run python other/calendar_tools.py --authorize.")
        flow = InstalledAppFlow.from_client_secrets_file(str(CREDENTIALS), SCOPES)
        credentials = flow.run_local_server(port=0)
    if not TOKEN.is_file() or TOKEN.read_text() != credentials.to_json():
        with TOKEN.open("w", opener=private_file) as stream:
            stream.write(credentials.to_json())
    return build("calendar", "v3", credentials=credentials, cache_discovery=False)


def private_file(path, flags):
    import os

    return os.open(path, flags, 0o600)


def today_schedule(service, day=None):
    day = day or datetime.now(ZONE).date()
    start = datetime.combine(day, time.min, ZONE)
    end = datetime.combine(day + timedelta(days=1), time.min, ZONE)
    options = {
        "calendarId": "primary", "timeMin": start.isoformat(), "timeMax": end.isoformat(),
        "timeZone": ZONE.key, "singleEvents": True, "orderBy": "startTime",
    }
    entries = []
    while True:
        response = service.events().list(**options).execute()
        for event in response.get("items", []):
            when = event["start"]
            label = when.get("dateTime") or f"{when['date']} (all day)"
            entries.append(f"{label} | {event.get('summary', '(untitled)')}")
        if not response.get("nextPageToken"):
            return "\n".join(entries) or f"No events on {day} ({ZONE.key})."
        options["pageToken"] = response["nextPageToken"]


def event_details(title, day, start_time, end_time):
    if not title.strip():
        raise ValueError("Enter an event title.")
    day = date.fromisoformat(day)
    start = datetime.combine(day, time.fromisoformat(start_time), ZONE)
    end = datetime.combine(day, time.fromisoformat(end_time), ZONE)
    if end <= start:
        raise ValueError("The end time must be after the start time.")
    return {
        "id": uuid4().hex,
        "summary": title.strip(),
        "start": {"dateTime": start.isoformat(), "timeZone": ZONE.key},
        "end": {"dateTime": end.isoformat(), "timeZone": ZONE.key},
    }


def create_event(service, event):
    try:
        saved = service.events().insert(calendarId="primary", body=event, sendUpdates="none").execute()
    except Exception as error:
        if getattr(getattr(error, "resp", None), "status", None) != 409:
            raise
        saved = service.events().get(calendarId="primary", eventId=event["id"]).execute()
    return f"Created {saved['summary']} | {saved.get('htmlLink', saved['id'])}"


if __name__ == "__main__":
    if sys.argv[1:] != ["--authorize"]:
        raise SystemExit("Usage: python other/calendar_tools.py --authorize")
    calendar_service(authorize=True)
    print("Google Calendar authorized.")
