"""Check Calendar requests and the approval boundary without Google credentials."""

import unittest
from datetime import date
from unittest.mock import MagicMock, patch

from agent import LabAgent
from calendar_tools import event_details, today_schedule


class CalendarTests(unittest.TestCase):
    def test_lists_paginated_schedule_with_colombo_bounds(self):
        service = MagicMock()
        event_api = service.events.return_value
        event_api.list.return_value.execute.side_effect = [
            {"items": [{"summary": "Workshop", "start": {"date": "2026-11-26"}}], "nextPageToken": "next"},
            {"items": [{"summary": "Lecture", "start": {"dateTime": "2026-11-26T09:00:00+05:30"}}]},
        ]
        schedule = today_schedule(service, date(2026, 11, 26))
        self.assertIn("2026-11-26 (all day) | Workshop", schedule)
        self.assertIn("2026-11-26T09:00:00+05:30 | Lecture", schedule)
        first, second = [call.kwargs for call in event_api.list.call_args_list]
        self.assertEqual(first["timeMin"], "2026-11-26T00:00:00+05:30")
        self.assertEqual(first["timeMax"], "2026-11-27T00:00:00+05:30")
        self.assertEqual(second["pageToken"], "next")

    def test_event_requires_explicit_confirmation(self):
        assistant = LabAgent("D")
        service = MagicMock()
        api = service.events.return_value
        api.insert.return_value.execute.return_value = {"summary": "Lab 6 test", "id": "fake-id"}
        with patch("agent.calendar_service", return_value=service):
            self.assertIn("no pending", assistant.ask("CONFIRM EVENT"))
            assistant.propose_calendar_event("Lab 6 test", "2026-11-26", "10:00", "10:30")
            self.assertIn("pending", assistant.ask("yes"))
            api.insert.assert_not_called()
            event = assistant.pending_event
            self.assertIn("Created Lab 6 test", assistant.ask("CONFIRM EVENT"))
            api.insert.assert_called_once_with(calendarId="primary", body=event, sendUpdates="none")
            self.assertIn("no pending", assistant.ask("CONFIRM EVENT"))

    def test_cancel_discards_pending_event(self):
        assistant = LabAgent("D")
        assistant.propose_calendar_event("Lab 6 test", "2026-11-26", "10:00", "10:30")
        self.assertEqual(assistant.ask("CANCEL EVENT"), "Pending event cleared.")
        self.assertIsNone(assistant.pending_event)

    def test_rejects_end_before_start(self):
        with self.assertRaisesRegex(ValueError, "end time"):
            event_details("Lab 6 test", "2026-11-26", "10:30", "10:00")


if __name__ == "__main__":
    unittest.main()
