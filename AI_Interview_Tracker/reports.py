"""
reports.py
----------
Generates dashboards and reports by combining data from the application,
interview, question, and performance managers. This module contains no
file I/O of its own - it simply reads data through the other managers and
presents it (business logic / aggregation layer only).
"""

from datetime import datetime
from collections import Counter


class ReportManager:
    """Builds dashboard statistics and various reports for a user."""

    def __init__(self, application_manager, interview_manager, round_manager,
                 question_manager, performance_manager):
        self.application_manager = application_manager
        self.interview_manager = interview_manager
        self.round_manager = round_manager
        self.question_manager = question_manager
        self.performance_manager = performance_manager

    # ---------- dashboard ----------

    def dashboard_stats(self, username):
        """
        Build the summary numbers shown on the main dashboard:
        total applications, total interviews, upcoming/completed
        interviews, selected/rejected counts, and success rate.
        """
        applications = self.application_manager.get_all_for_user(username)
        interviews = self.interview_manager.get_all_for_user(username)

        today_str = datetime.now().strftime("%Y-%m-%d")
        upcoming = [i for i in interviews if i.status == "Scheduled" and i.date >= today_str]
        completed = [i for i in interviews if i.status == "Completed"]

        selected = [a for a in applications if a.status in ("Offer Received", "Joined")]
        rejected = [a for a in applications if a.status == "Rejected"]

        total_decided = len(selected) + len(rejected)
        success_rate = round((len(selected) / total_decided) * 100, 1) if total_decided else 0.0

        return {
            "total_applications": len(applications),
            "total_interviews": len(interviews),
            "upcoming_interviews": len(upcoming),
            "completed_interviews": len(completed),
            "selected_count": len(selected),
            "rejected_count": len(rejected),
            "success_rate": success_rate,
        }

    # ---------- reports ----------

    def interview_history(self, username):
        """Return all interviews for a user, most recent first."""
        interviews = self.interview_manager.get_all_for_user(username)
        return sorted(interviews, key=lambda i: i.date, reverse=True)

    def company_wise_summary(self, username):
        """
        Return a dict mapping company name -> number of interviews,
        useful for seeing which companies a user has interviewed with most.
        """
        interviews = self.interview_manager.get_all_for_user(username)
        counter = Counter(i.company_name for i in interviews)
        return dict(sorted(counter.items(), key=lambda item: item[1], reverse=True))

    def monthly_summary(self, username):
        """
        Return a dict mapping 'YYYY-MM' -> number of interviews scheduled
        in that month.
        """
        interviews = self.interview_manager.get_all_for_user(username)
        counter = Counter()
        for interview in interviews:
            if interview.date and len(interview.date) >= 7:
                month_key = interview.date[:7]  # "YYYY-MM"
                counter[month_key] += 1
        return dict(sorted(counter.items()))

    def performance_summary(self, username):
        """Return the average performance ratings for a user, or None."""
        return self.performance_manager.average_scores(username)

    def frequently_asked_questions(self, username, top_n=5):
        """Return the most common question topics a user has logged."""
        return self.question_manager.most_frequent_topics(username, top_n=top_n)
