"""
performance.py
--------------
Tracks a user's self-assessed performance for each interview:
technical, communication, confidence, and problem-solving ratings,
plus an overall score computed from those ratings.
"""

from storage import load_data, save_data, get_next_id


class PerformanceRecord:
    """Represents a performance rating for one interview."""

    def __init__(self, record_id, owner_username, interview_id, company_name,
                 technical_rating, communication_rating, confidence_rating,
                 problem_solving_rating, remarks=""):
        self.id = record_id
        self.owner_username = owner_username
        self.interview_id = interview_id
        self.company_name = company_name
        self.technical_rating = technical_rating
        self.communication_rating = communication_rating
        self.confidence_rating = confidence_rating
        self.problem_solving_rating = problem_solving_rating
        self.remarks = remarks

    @property
    def overall_score(self):
        """
        Overall score is the average of the four individual ratings,
        rounded to one decimal place. Computed on the fly (never stored
        stale) so it always reflects the current ratings.
        """
        ratings = [
            self.technical_rating,
            self.communication_rating,
            self.confidence_rating,
            self.problem_solving_rating,
        ]
        return round(sum(ratings) / len(ratings), 1)

    def to_dict(self):
        return {
            "id": self.id,
            "owner_username": self.owner_username,
            "interview_id": self.interview_id,
            "company_name": self.company_name,
            "technical_rating": self.technical_rating,
            "communication_rating": self.communication_rating,
            "confidence_rating": self.confidence_rating,
            "problem_solving_rating": self.problem_solving_rating,
            "remarks": self.remarks,
        }

    @staticmethod
    def from_dict(data):
        return PerformanceRecord(
            record_id=data.get("id"),
            owner_username=data.get("owner_username"),
            interview_id=data.get("interview_id"),
            company_name=data.get("company_name"),
            technical_rating=data.get("technical_rating", 0),
            communication_rating=data.get("communication_rating", 0),
            confidence_rating=data.get("confidence_rating", 0),
            problem_solving_rating=data.get("problem_solving_rating", 0),
            remarks=data.get("remarks", ""),
        )


class PerformanceManager:
    """Manages performance records across all interviews and users."""

    # Performance data is stored inside reports.json since it's a
    # secondary, analysis-oriented dataset rather than a primary entity.
    FILE_NAME = "reports.json"
    KEY = "performance_records"

    def __init__(self):
        self.records = self._load()

    def _load(self):
        raw = load_data(self.FILE_NAME)
        # reports.json stores a dict wrapper, not a bare list, so it can
        # hold multiple kinds of derived data (performance + saved reports).
        if isinstance(raw, list):
            raw = {}
        performance_list = raw.get(self.KEY, [])
        return [PerformanceRecord.from_dict(r) for r in performance_list]

    def _save(self):
        raw = load_data(self.FILE_NAME)
        if isinstance(raw, list):
            raw = {}
        raw[self.KEY] = [r.to_dict() for r in self.records]
        return save_data(self.FILE_NAME, raw)

    def get_all_for_user(self, username):
        return [r for r in self.records if r.owner_username == username]

    def add_record(self, username, interview_id, company_name,
                   technical_rating, communication_rating,
                   confidence_rating, problem_solving_rating, remarks=""):
        record = PerformanceRecord(
            record_id=get_next_id([r.to_dict() for r in self.records]),
            owner_username=username,
            interview_id=interview_id,
            company_name=company_name,
            technical_rating=technical_rating,
            communication_rating=communication_rating,
            confidence_rating=confidence_rating,
            problem_solving_rating=problem_solving_rating,
            remarks=remarks,
        )
        self.records.append(record)
        self._save()
        return True, "Performance record saved successfully.", record

    def average_scores(self, username):
        """Return average ratings across all of a user's interviews."""
        user_records = self.get_all_for_user(username)
        if not user_records:
            return None

        count = len(user_records)
        return {
            "technical": round(sum(r.technical_rating for r in user_records) / count, 1),
            "communication": round(sum(r.communication_rating for r in user_records) / count, 1),
            "confidence": round(sum(r.confidence_rating for r in user_records) / count, 1),
            "problem_solving": round(sum(r.problem_solving_rating for r in user_records) / count, 1),
            "overall": round(sum(r.overall_score for r in user_records) / count, 1),
        }
