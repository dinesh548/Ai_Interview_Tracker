"""
rounds.py
---------
Handles individual interview rounds (Aptitude, Coding, Technical,
Managerial, HR) that belong to a specific interview.
"""

from storage import load_data, save_data, get_next_id

ROUND_TYPES = ["Aptitude", "Coding", "Technical", "Managerial", "HR"]
ROUND_RESULTS = ["Pending", "Passed", "Failed"]


class InterviewRound:
    """Represents a single round within an interview."""

    def __init__(self, round_id, owner_username, interview_id, round_name,
                 date, duration_minutes, result="Pending", feedback=""):
        self.id = round_id
        self.owner_username = owner_username
        self.interview_id = interview_id
        self.round_name = round_name
        self.date = date
        self.duration_minutes = duration_minutes
        self.result = result
        self.feedback = feedback

    def to_dict(self):
        return {
            "id": self.id,
            "owner_username": self.owner_username,
            "interview_id": self.interview_id,
            "round_name": self.round_name,
            "date": self.date,
            "duration_minutes": self.duration_minutes,
            "result": self.result,
            "feedback": self.feedback,
        }

    @staticmethod
    def from_dict(data):
        return InterviewRound(
            round_id=data.get("id"),
            owner_username=data.get("owner_username"),
            interview_id=data.get("interview_id"),
            round_name=data.get("round_name"),
            date=data.get("date", ""),
            duration_minutes=data.get("duration_minutes", 0),
            result=data.get("result", "Pending"),
            feedback=data.get("feedback", ""),
        )


class RoundManager:
    """Manages interview rounds across all interviews and users."""

    FILE_NAME = "rounds.json"

    def __init__(self):
        self.rounds = self._load()

    def _load(self):
        return [InterviewRound.from_dict(r) for r in load_data(self.FILE_NAME)]

    def _save(self):
        return save_data(self.FILE_NAME, [r.to_dict() for r in self.rounds])

    def get_all_for_user(self, username):
        return [r for r in self.rounds if r.owner_username == username]

    def get_for_interview(self, username, interview_id):
        return [
            r for r in self.rounds
            if r.owner_username == username and r.interview_id == interview_id
        ]

    def add_round(self, username, interview_id, round_name, date,
                  duration_minutes, result="Pending", feedback=""):
        round_obj = InterviewRound(
            round_id=get_next_id([r.to_dict() for r in self.rounds]),
            owner_username=username,
            interview_id=interview_id,
            round_name=round_name,
            date=date,
            duration_minutes=duration_minutes,
            result=result,
            feedback=feedback,
        )
        self.rounds.append(round_obj)
        self._save()
        return True, "Interview round added successfully.", round_obj

    def get_by_id(self, username, round_id):
        for r in self.rounds:
            if r.id == round_id and r.owner_username == username:
                return r
        return None

    def update_round(self, username, round_id, **fields):
        round_obj = self.get_by_id(username, round_id)
        if not round_obj:
            return False, "Round not found."

        for key, value in fields.items():
            if value is not None and hasattr(round_obj, key):
                setattr(round_obj, key, value)

        self._save()
        return True, "Round updated successfully."

    def delete_round(self, username, round_id):
        round_obj = self.get_by_id(username, round_id)
        if not round_obj:
            return False, "Round not found."

        self.rounds = [r for r in self.rounds if r.id != round_id]
        self._save()
        return True, "Round deleted successfully."
