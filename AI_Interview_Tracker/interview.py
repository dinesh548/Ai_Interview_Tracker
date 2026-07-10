"""
interview.py
------------
Handles scheduling, editing, cancelling, and completing interviews.
Each interview links back to a company and role, and stores date, time,
mode (Online/Offline/Phone), a meeting link, and free-form notes.
"""

from storage import load_data, save_data, get_next_id

INTERVIEW_MODES = ["Online", "Offline", "Telephonic"]

# Lifecycle states of a scheduled interview.
INTERVIEW_STATUSES = ["Scheduled", "Completed", "Cancelled"]


class Interview:
    """Represents a single scheduled interview."""

    def __init__(self, interview_id, owner_username, company_name, role,
                 date, time, mode, link="", notes="", status="Scheduled"):
        self.id = interview_id
        self.owner_username = owner_username
        self.company_name = company_name
        self.role = role
        self.date = date
        self.time = time
        self.mode = mode
        self.link = link
        self.notes = notes
        self.status = status

    def to_dict(self):
        return {
            "id": self.id,
            "owner_username": self.owner_username,
            "company_name": self.company_name,
            "role": self.role,
            "date": self.date,
            "time": self.time,
            "mode": self.mode,
            "link": self.link,
            "notes": self.notes,
            "status": self.status,
        }

    @staticmethod
    def from_dict(data):
        return Interview(
            interview_id=data.get("id"),
            owner_username=data.get("owner_username"),
            company_name=data.get("company_name"),
            role=data.get("role"),
            date=data.get("date"),
            time=data.get("time"),
            mode=data.get("mode"),
            link=data.get("link", ""),
            notes=data.get("notes", ""),
            status=data.get("status", "Scheduled"),
        )


class InterviewManager:
    """Manages the collection of interviews for all users."""

    FILE_NAME = "interviews.json"

    def __init__(self):
        self.interviews = self._load()

    def _load(self):
        return [Interview.from_dict(r) for r in load_data(self.FILE_NAME)]

    def _save(self):
        return save_data(self.FILE_NAME, [i.to_dict() for i in self.interviews])

    def get_all_for_user(self, username):
        return [i for i in self.interviews if i.owner_username == username]

    def schedule_interview(self, username, company_name, role, date, time,
                            mode, link="", notes=""):
        interview = Interview(
            interview_id=get_next_id([i.to_dict() for i in self.interviews]),
            owner_username=username,
            company_name=company_name,
            role=role,
            date=date,
            time=time,
            mode=mode,
            link=link,
            notes=notes,
            status="Scheduled",
        )
        self.interviews.append(interview)
        self._save()
        return True, "Interview scheduled successfully.", interview

    def get_by_id(self, username, interview_id):
        for i in self.interviews:
            if i.id == interview_id and i.owner_username == username:
                return i
        return None

    def edit_interview(self, username, interview_id, **fields):
        interview = self.get_by_id(username, interview_id)
        if not interview:
            return False, "Interview not found."

        for key, value in fields.items():
            if value is not None and hasattr(interview, key):
                setattr(interview, key, value)

        self._save()
        return True, "Interview updated successfully."

    def cancel_interview(self, username, interview_id):
        interview = self.get_by_id(username, interview_id)
        if not interview:
            return False, "Interview not found."
        if interview.status == "Completed":
            return False, "Cannot cancel an already completed interview."

        interview.status = "Cancelled"
        self._save()
        return True, "Interview cancelled."

    def mark_completed(self, username, interview_id):
        interview = self.get_by_id(username, interview_id)
        if not interview:
            return False, "Interview not found."
        if interview.status == "Cancelled":
            return False, "Cannot complete a cancelled interview."

        interview.status = "Completed"
        self._save()
        return True, "Interview marked as completed."

    def get_upcoming(self, username, today_str):
        """Return scheduled interviews on or after today's date."""
        return [
            i for i in self.get_all_for_user(username)
            if i.status == "Scheduled" and i.date >= today_str
        ]

    def get_completed(self, username):
        return [i for i in self.get_all_for_user(username) if i.status == "Completed"]
