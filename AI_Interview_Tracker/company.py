"""
company.py
----------
Handles companies that a user is applying to / interviewing with.
Provides full CRUD (Create, Read, Update, Delete) operations.
"""

from storage import load_data, save_data, get_next_id


class Company:
    """Represents a single company record."""

    def __init__(self, company_id, owner_username, name, industry="",
                 website="", location="", notes=""):
        self.id = company_id
        self.owner_username = owner_username
        self.name = name
        self.industry = industry
        self.website = website
        self.location = location
        self.notes = notes

    def to_dict(self):
        return {
            "id": self.id,
            "owner_username": self.owner_username,
            "name": self.name,
            "industry": self.industry,
            "website": self.website,
            "location": self.location,
            "notes": self.notes,
        }

    @staticmethod
    def from_dict(data):
        return Company(
            company_id=data.get("id"),
            owner_username=data.get("owner_username"),
            name=data.get("name"),
            industry=data.get("industry", ""),
            website=data.get("website", ""),
            location=data.get("location", ""),
            notes=data.get("notes", ""),
        )


class CompanyManager:
    """Manages the collection of companies for all users."""

    FILE_NAME = "companies.json"

    def __init__(self):
        self.companies = self._load()

    def _load(self):
        return [Company.from_dict(record) for record in load_data(self.FILE_NAME)]

    def _save(self):
        return save_data(self.FILE_NAME, [c.to_dict() for c in self.companies])

    def get_all_for_user(self, username):
        """Return only the companies that belong to the given user."""
        return [c for c in self.companies if c.owner_username == username]

    def exists_for_user(self, username, name):
        """Check for a duplicate company name (case-insensitive) for this user."""
        return any(
            c.owner_username == username and c.name.lower() == name.lower()
            for c in self.companies
        )

    def add_company(self, username, name, industry="", website="", location="", notes=""):
        if self.exists_for_user(username, name):
            return False, "You already added a company with this name.", None

        company = Company(
            company_id=get_next_id([c.to_dict() for c in self.companies]),
            owner_username=username,
            name=name,
            industry=industry,
            website=website,
            location=location,
            notes=notes,
        )
        self.companies.append(company)
        self._save()
        return True, "Company added successfully.", company

    def get_by_id(self, username, company_id):
        for c in self.companies:
            if c.id == company_id and c.owner_username == username:
                return c
        return None

    def update_company(self, username, company_id, **fields):
        company = self.get_by_id(username, company_id)
        if not company:
            return False, "Company not found."

        for key, value in fields.items():
            if value is not None and hasattr(company, key):
                setattr(company, key, value)

        self._save()
        return True, "Company updated successfully."

    def delete_company(self, username, company_id):
        company = self.get_by_id(username, company_id)
        if not company:
            return False, "Company not found."

        self.companies = [c for c in self.companies if c.id != company_id]
        self._save()
        return True, "Company deleted successfully."
