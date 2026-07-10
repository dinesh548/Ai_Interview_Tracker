"""
application.py
--------------
Handles job applications: company applied to, role, location, package,
applied date, and current status in the hiring pipeline.
"""

from storage import load_data, save_data, get_next_id

# Allowed application statuses, in the typical order they progress through.
APPLICATION_STATUSES = [
    "Applied",
    "Shortlisted",
    "Interview Scheduled",
    "Rejected",
    "Offer Received",
    "Joined",
]


class JobApplication:
    """Represents a single job application record."""

    def __init__(self, application_id, owner_username, company_name, role,
                 location, package, applied_date, status="Applied"):
        self.id = application_id
        self.owner_username = owner_username
        self.company_name = company_name
        self.role = role
        self.location = location
        self.package = package
        self.applied_date = applied_date
        self.status = status

    def to_dict(self):
        return {
            "id": self.id,
            "owner_username": self.owner_username,
            "company_name": self.company_name,
            "role": self.role,
            "location": self.location,
            "package": self.package,
            "applied_date": self.applied_date,
            "status": self.status,
        }

    @staticmethod
    def from_dict(data):
        return JobApplication(
            application_id=data.get("id"),
            owner_username=data.get("owner_username"),
            company_name=data.get("company_name"),
            role=data.get("role"),
            location=data.get("location", ""),
            package=data.get("package", 0),
            applied_date=data.get("applied_date", ""),
            status=data.get("status", "Applied"),
        )


class ApplicationManager:
    """Manages the collection of job applications for all users."""

    FILE_NAME = "applications.json"

    def __init__(self):
        self.applications = self._load()

    def _load(self):
        return [JobApplication.from_dict(r) for r in load_data(self.FILE_NAME)]

    def _save(self):
        return save_data(self.FILE_NAME, [a.to_dict() for a in self.applications])

    def get_all_for_user(self, username):
        return [a for a in self.applications if a.owner_username == username]

    def add_application(self, username, company_name, role, location, package,
                         applied_date, status="Applied"):
        application = JobApplication(
            application_id=get_next_id([a.to_dict() for a in self.applications]),
            owner_username=username,
            company_name=company_name,
            role=role,
            location=location,
            package=package,
            applied_date=applied_date,
            status=status,
        )
        self.applications.append(application)
        self._save()
        return True, "Job application added successfully.", application

    def get_by_id(self, username, application_id):
        for a in self.applications:
            if a.id == application_id and a.owner_username == username:
                return a
        return None

    def update_application(self, username, application_id, **fields):
        application = self.get_by_id(username, application_id)
        if not application:
            return False, "Application not found."

        for key, value in fields.items():
            if value is not None and hasattr(application, key):
                setattr(application, key, value)

        self._save()
        return True, "Application updated successfully."

    def update_status(self, username, application_id, new_status):
        if new_status not in APPLICATION_STATUSES:
            return False, "Invalid status."
        return self.update_application(username, application_id, status=new_status)

    def delete_application(self, username, application_id):
        application = self.get_by_id(username, application_id)
        if not application:
            return False, "Application not found."

        self.applications = [a for a in self.applications if a.id != application_id]
        self._save()
        return True, "Application deleted successfully."

    # ---------- search helpers ----------

    def search(self, username, company=None, role=None, status=None, applied_date=None):
        """Search a user's applications by any combination of fields."""
        results = self.get_all_for_user(username)

        if company:
            results = [a for a in results if company.lower() in a.company_name.lower()]
        if role:
            results = [a for a in results if role.lower() in a.role.lower()]
        if status:
            results = [a for a in results if a.status.lower() == status.lower()]
        if applied_date:
            results = [a for a in results if a.applied_date == applied_date]

        return results
