"""
menu.py
-------
The presentation layer of the application. Contains the `Menu` class which
displays all menu screens, collects user input, and calls into the manager
classes (UserManager, CompanyManager, etc.) to perform the actual work.

Keeping this separate from the manager classes follows the "separate
business logic from file handling / presentation" requirement.
"""

from user import UserManager
from company import CompanyManager
from application import ApplicationManager, APPLICATION_STATUSES
from interview import InterviewManager, INTERVIEW_MODES
from rounds import RoundManager, ROUND_TYPES, ROUND_RESULTS
from questions import QuestionManager, DIFFICULTY_LEVELS
from performance import PerformanceManager
from reports import ReportManager

from utils import (
    clear_screen, pause, print_header, print_line,
    get_non_empty_input, get_optional_input, get_valid_email,
    get_valid_date, get_valid_time, get_valid_int, get_valid_float,
    get_choice_from_list, get_yes_no, timestamp_now,
)
from datetime import datetime


class Menu:
    """Top-level controller that drives the whole console application."""

    def __init__(self):
        # Every manager loads its own data from disk on creation.
        self.user_manager = UserManager()
        self.company_manager = CompanyManager()
        self.application_manager = ApplicationManager()
        self.interview_manager = InterviewManager()
        self.round_manager = RoundManager()
        self.question_manager = QuestionManager()
        self.performance_manager = PerformanceManager()
        self.report_manager = ReportManager(
            self.application_manager,
            self.interview_manager,
            self.round_manager,
            self.question_manager,
            self.performance_manager,
        )

        self.current_user = None  # Set once a user logs in.

    # ======================================================================
    # APPLICATION ENTRY POINT
    # ======================================================================

    def run(self):
        """Main entry point: show the welcome screen until the user quits."""
        while True:
            if not self.current_user:
                if not self._welcome_screen():
                    break  # User chose to exit.
            else:
                self._main_menu()

    def _welcome_screen(self):
        """Shown before login. Returns False if the user wants to quit."""
        clear_screen()
        print_header("AI INTERVIEW TRACKER")
        print("1. Login")
        print("2. Register")
        print("3. Exit")
        choice = input("\nEnter choice: ").strip()

        if choice == "1":
            self._login_flow()
        elif choice == "2":
            self._register_flow()
        elif choice == "3":
            print("\nGoodbye! Good luck with your interviews.")
            return False
        else:
            print("Invalid choice.")
            pause()
        return True

    # ======================================================================
    # USER MANAGEMENT
    # ======================================================================

    def _register_flow(self):
        clear_screen()
        print_header("REGISTER NEW USER")
        try:
            username = get_non_empty_input("Choose a username: ")
            password = get_non_empty_input("Choose a password: ")
            full_name = get_non_empty_input("Full name: ")
            email = get_valid_email("Email: ")
            phone = get_optional_input("Phone (optional): ")

            success, message = self.user_manager.register_user(
                username, password, full_name, email, phone
            )
            print(("\n[OK] " if success else "\n[Error] ") + message)
        except Exception as error:
            print(f"\n[Error] Registration failed: {error}")
        pause()

    def _login_flow(self):
        clear_screen()
        print_header("LOGIN")
        try:
            username = get_non_empty_input("Username: ")
            password = get_non_empty_input("Password: ")
            user = self.user_manager.login(username, password)
            if user:
                self.current_user = user
                print(f"\nWelcome back, {user.full_name}!")
            else:
                print("\n[Error] Invalid username or password.")
        except Exception as error:
            print(f"\n[Error] Login failed: {error}")
        pause()

    def _profile_menu(self):
        while True:
            clear_screen()
            print_header("MY PROFILE")
            user = self.current_user
            print(f"Username : {user.username}")
            print(f"Full Name: {user.full_name}")
            print(f"Email    : {user.email}")
            print(f"Phone    : {user.phone or '-'}")
            print(f"Joined   : {user.created_at}")
            print_line()
            print("1. Update Profile")
            print("2. Change Password")
            print("3. Back")
            choice = input("\nEnter choice: ").strip()

            if choice == "1":
                self._update_profile()
            elif choice == "2":
                self._change_password()
            elif choice == "3":
                return
            else:
                print("Invalid choice.")
                pause()

    def _update_profile(self):
        clear_screen()
        print_header("UPDATE PROFILE")
        try:
            print("Leave a field blank to keep it unchanged.")
            full_name = get_optional_input(f"Full name [{self.current_user.full_name}]: ")
            email = get_optional_input(f"Email [{self.current_user.email}]: ")
            if email and not self._looks_like_email(email):
                print("\n[Error] Invalid email format. Profile not updated.")
                pause()
                return
            phone = get_optional_input(f"Phone [{self.current_user.phone}]: ")

            success, message = self.user_manager.update_profile(
                self.current_user,
                full_name=full_name or None,
                email=email or None,
                phone=phone if phone else None,
            )
            print(("\n[OK] " if success else "\n[Error] ") + message)
        except Exception as error:
            print(f"\n[Error] Could not update profile: {error}")
        pause()

    @staticmethod
    def _looks_like_email(value):
        import re
        return bool(re.match(r"^[\w\.\-]+@[\w\-]+\.[\w\.\-]+$", value))

    def _change_password(self):
        clear_screen()
        print_header("CHANGE PASSWORD")
        try:
            old_password = get_non_empty_input("Current password: ")
            new_password = get_non_empty_input("New password: ")
            confirm_password = get_non_empty_input("Confirm new password: ")

            if new_password != confirm_password:
                print("\n[Error] New passwords do not match.")
            else:
                success, message = self.user_manager.change_password(
                    self.current_user, old_password, new_password
                )
                print(("\n[OK] " if success else "\n[Error] ") + message)
        except Exception as error:
            print(f"\n[Error] Could not change password: {error}")
        pause()

    # ======================================================================
    # MAIN MENU (after login)
    # ======================================================================

    def _main_menu(self):
        clear_screen()
        print_header(f"MAIN MENU - {self.current_user.full_name}")
        print("1. Dashboard")
        print("2. Companies")
        print("3. Job Applications")
        print("4. Interviews")
        print("5. Interview Rounds")
        print("6. Question Tracker")
        print("7. Performance Tracker")
        print("8. Search")
        print("9. Reports")
        print("10. My Profile")
        print("11. Logout")
        print("12. Exit")
        choice = input("\nEnter choice: ").strip()

        actions = {
            "1": self._show_dashboard,
            "2": self._company_menu,
            "3": self._application_menu,
            "4": self._interview_menu,
            "5": self._round_menu,
            "6": self._question_menu,
            "7": self._performance_menu,
            "8": self._search_menu,
            "9": self._reports_menu,
            "10": self._profile_menu,
        }

        if choice in actions:
            actions[choice]()
        elif choice == "11":
            self.current_user = None
            print("\nLogged out successfully.")
            pause()
        elif choice == "12":
            print("\nGoodbye! Good luck with your interviews.")
            exit(0)
        else:
            print("Invalid choice.")
            pause()

    # ======================================================================
    # DASHBOARD
    # ======================================================================

    def _show_dashboard(self):
        clear_screen()
        print_header("DASHBOARD")
        try:
            stats = self.report_manager.dashboard_stats(self.current_user.username)
            print(f"Total Applications    : {stats['total_applications']}")
            print(f"Total Interviews      : {stats['total_interviews']}")
            print(f"Upcoming Interviews   : {stats['upcoming_interviews']}")
            print(f"Completed Interviews  : {stats['completed_interviews']}")
            print(f"Selected              : {stats['selected_count']}")
            print(f"Rejected              : {stats['rejected_count']}")
            print(f"Success Rate          : {stats['success_rate']}%")
        except Exception as error:
            print(f"[Error] Could not load dashboard: {error}")
        pause()

    # ======================================================================
    # COMPANY MANAGEMENT
    # ======================================================================

    def _company_menu(self):
        while True:
            clear_screen()
            print_header("COMPANY MANAGEMENT")
            print("1. Add Company")
            print("2. View Companies")
            print("3. Update Company")
            print("4. Delete Company")
            print("5. Back")
            choice = input("\nEnter choice: ").strip()

            if choice == "1":
                self._add_company()
            elif choice == "2":
                self._view_companies()
            elif choice == "3":
                self._update_company()
            elif choice == "4":
                self._delete_company()
            elif choice == "5":
                return
            else:
                print("Invalid choice.")
                pause()

    def _add_company(self):
        clear_screen()
        print_header("ADD COMPANY")
        try:
            name = get_non_empty_input("Company name: ")
            industry = get_optional_input("Industry (optional): ")
            website = get_optional_input("Website (optional): ")
            location = get_optional_input("Location (optional): ")
            notes = get_optional_input("Notes (optional): ")

            success, message, _ = self.company_manager.add_company(
                self.current_user.username, name, industry, website, location, notes
            )
            print(("\n[OK] " if success else "\n[Error] ") + message)
        except Exception as error:
            print(f"\n[Error] Could not add company: {error}")
        pause()

    def _view_companies(self):
        clear_screen()
        print_header("MY COMPANIES")
        companies = self.company_manager.get_all_for_user(self.current_user.username)
        if not companies:
            print("No companies added yet.")
        for c in companies:
            print_line()
            print(f"ID: {c.id} | Name: {c.name}")
            print(f"Industry: {c.industry or '-'} | Location: {c.location or '-'}")
            print(f"Website : {c.website or '-'}")
            if c.notes:
                print(f"Notes   : {c.notes}")
        pause()

    def _update_company(self):
        clear_screen()
        print_header("UPDATE COMPANY")
        try:
            self._view_companies_brief()
            company_id = get_valid_int("Enter Company ID to update: ", min_value=1)
            company = self.company_manager.get_by_id(self.current_user.username, company_id)
            if not company:
                print("\n[Error] Company not found.")
                pause()
                return

            print("Leave a field blank to keep it unchanged.")
            name = get_optional_input(f"Name [{company.name}]: ")
            industry = get_optional_input(f"Industry [{company.industry}]: ")
            website = get_optional_input(f"Website [{company.website}]: ")
            location = get_optional_input(f"Location [{company.location}]: ")
            notes = get_optional_input(f"Notes [{company.notes}]: ")

            success, message = self.company_manager.update_company(
                self.current_user.username, company_id,
                name=name or None, industry=industry or None,
                website=website or None, location=location or None,
                notes=notes or None,
            )
            print(("\n[OK] " if success else "\n[Error] ") + message)
        except Exception as error:
            print(f"\n[Error] Could not update company: {error}")
        pause()

    def _delete_company(self):
        clear_screen()
        print_header("DELETE COMPANY")
        try:
            self._view_companies_brief()
            company_id = get_valid_int("Enter Company ID to delete: ", min_value=1)
            if get_yes_no("Are you sure you want to delete this company?"):
                success, message = self.company_manager.delete_company(
                    self.current_user.username, company_id
                )
                print(("\n[OK] " if success else "\n[Error] ") + message)
            else:
                print("\nDeletion cancelled.")
        except Exception as error:
            print(f"\n[Error] Could not delete company: {error}")
        pause()

    def _view_companies_brief(self):
        companies = self.company_manager.get_all_for_user(self.current_user.username)
        if not companies:
            print("No companies added yet.")
        for c in companies:
            print(f"  ID {c.id}: {c.name}")
        print_line()

    # ======================================================================
    # JOB APPLICATION MANAGEMENT
    # ======================================================================

    def _application_menu(self):
        while True:
            clear_screen()
            print_header("JOB APPLICATION MANAGEMENT")
            print("1. Add Job Application")
            print("2. View Applications")
            print("3. Update Application")
            print("4. Update Status")
            print("5. Delete Application")
            print("6. Back")
            choice = input("\nEnter choice: ").strip()

            if choice == "1":
                self._add_application()
            elif choice == "2":
                self._view_applications()
            elif choice == "3":
                self._update_application()
            elif choice == "4":
                self._update_application_status()
            elif choice == "5":
                self._delete_application()
            elif choice == "6":
                return
            else:
                print("Invalid choice.")
                pause()

    def _add_application(self):
        clear_screen()
        print_header("ADD JOB APPLICATION")
        try:
            company_name = get_non_empty_input("Company name: ")
            role = get_non_empty_input("Role: ")
            location = get_optional_input("Job location: ")
            package = get_valid_float("Package (annual, e.g. 1200000): ", min_value=0)
            applied_date = get_valid_date("Applied date (YYYY-MM-DD): ")
            status = get_choice_from_list("Application status:", APPLICATION_STATUSES)

            success, message, _ = self.application_manager.add_application(
                self.current_user.username, company_name, role, location,
                package, applied_date, status
            )
            print(("\n[OK] " if success else "\n[Error] ") + message)
        except Exception as error:
            print(f"\n[Error] Could not add application: {error}")
        pause()

    def _view_applications(self):
        clear_screen()
        print_header("MY JOB APPLICATIONS")
        applications = self.application_manager.get_all_for_user(self.current_user.username)
        self._print_applications(applications)
        pause()

    @staticmethod
    def _print_applications(applications):
        if not applications:
            print("No job applications found.")
        for a in applications:
            print_line()
            print(f"ID: {a.id} | {a.company_name} - {a.role}")
            print(f"Location: {a.location or '-'} | Package: {a.package}")
            print(f"Applied : {a.applied_date} | Status: {a.status}")

    def _update_application(self):
        clear_screen()
        print_header("UPDATE JOB APPLICATION")
        try:
            self._view_applications_brief()
            app_id = get_valid_int("Enter Application ID to update: ", min_value=1)
            application = self.application_manager.get_by_id(self.current_user.username, app_id)
            if not application:
                print("\n[Error] Application not found.")
                pause()
                return

            print("Leave a field blank to keep it unchanged.")
            company_name = get_optional_input(f"Company [{application.company_name}]: ")
            role = get_optional_input(f"Role [{application.role}]: ")
            location = get_optional_input(f"Location [{application.location}]: ")
            package_raw = get_optional_input(f"Package [{application.package}]: ")
            package = float(package_raw) if package_raw else None

            success, message = self.application_manager.update_application(
                self.current_user.username, app_id,
                company_name=company_name or None, role=role or None,
                location=location or None, package=package,
            )
            print(("\n[OK] " if success else "\n[Error] ") + message)
        except Exception as error:
            print(f"\n[Error] Could not update application: {error}")
        pause()

    def _update_application_status(self):
        clear_screen()
        print_header("UPDATE APPLICATION STATUS")
        try:
            self._view_applications_brief()
            app_id = get_valid_int("Enter Application ID: ", min_value=1)
            new_status = get_choice_from_list("New status:", APPLICATION_STATUSES)
            success, message = self.application_manager.update_status(
                self.current_user.username, app_id, new_status
            )
            print(("\n[OK] " if success else "\n[Error] ") + message)
        except Exception as error:
            print(f"\n[Error] Could not update status: {error}")
        pause()

    def _delete_application(self):
        clear_screen()
        print_header("DELETE JOB APPLICATION")
        try:
            self._view_applications_brief()
            app_id = get_valid_int("Enter Application ID to delete: ", min_value=1)
            if get_yes_no("Are you sure you want to delete this application?"):
                success, message = self.application_manager.delete_application(
                    self.current_user.username, app_id
                )
                print(("\n[OK] " if success else "\n[Error] ") + message)
            else:
                print("\nDeletion cancelled.")
        except Exception as error:
            print(f"\n[Error] Could not delete application: {error}")
        pause()

    def _view_applications_brief(self):
        applications = self.application_manager.get_all_for_user(self.current_user.username)
        if not applications:
            print("No job applications found.")
        for a in applications:
            print(f"  ID {a.id}: {a.company_name} - {a.role} ({a.status})")
        print_line()

    # ======================================================================
    # INTERVIEW MANAGEMENT
    # ======================================================================

    def _interview_menu(self):
        while True:
            clear_screen()
            print_header("INTERVIEW MANAGEMENT")
            print("1. Schedule Interview")
            print("2. View Interviews")
            print("3. Edit Interview")
            print("4. Cancel Interview")
            print("5. Mark Interview as Completed")
            print("6. Back")
            choice = input("\nEnter choice: ").strip()

            if choice == "1":
                self._schedule_interview()
            elif choice == "2":
                self._view_interviews()
            elif choice == "3":
                self._edit_interview()
            elif choice == "4":
                self._cancel_interview()
            elif choice == "5":
                self._complete_interview()
            elif choice == "6":
                return
            else:
                print("Invalid choice.")
                pause()

    def _schedule_interview(self):
        clear_screen()
        print_header("SCHEDULE INTERVIEW")
        try:
            company_name = get_non_empty_input("Company name: ")
            role = get_non_empty_input("Role: ")
            date = get_valid_date("Date (YYYY-MM-DD): ")
            time = get_valid_time("Time (HH:MM): ")
            mode = get_choice_from_list("Interview mode:", INTERVIEW_MODES)
            link = get_optional_input("Interview link (optional): ")
            notes = get_optional_input("Notes (optional): ")

            success, message, _ = self.interview_manager.schedule_interview(
                self.current_user.username, company_name, role, date, time,
                mode, link, notes
            )
            print(("\n[OK] " if success else "\n[Error] ") + message)
        except Exception as error:
            print(f"\n[Error] Could not schedule interview: {error}")
        pause()

    def _view_interviews(self):
        clear_screen()
        print_header("MY INTERVIEWS")
        interviews = self.interview_manager.get_all_for_user(self.current_user.username)
        self._print_interviews(interviews)
        pause()

    @staticmethod
    def _print_interviews(interviews):
        if not interviews:
            print("No interviews found.")
        for i in interviews:
            print_line()
            print(f"ID: {i.id} | {i.company_name} - {i.role} | Status: {i.status}")
            print(f"Date: {i.date} {i.time} | Mode: {i.mode}")
            if i.link:
                print(f"Link : {i.link}")
            if i.notes:
                print(f"Notes: {i.notes}")

    def _edit_interview(self):
        clear_screen()
        print_header("EDIT INTERVIEW")
        try:
            self._view_interviews_brief()
            interview_id = get_valid_int("Enter Interview ID to edit: ", min_value=1)
            interview = self.interview_manager.get_by_id(self.current_user.username, interview_id)
            if not interview:
                print("\n[Error] Interview not found.")
                pause()
                return

            print("Leave a field blank to keep it unchanged.")
            date = get_optional_input(f"Date [{interview.date}]: ")
            if date:
                from utils import DATE_FORMAT
                try:
                    datetime.strptime(date, DATE_FORMAT)
                except ValueError:
                    print("\n[Error] Invalid date format. Update cancelled.")
                    pause()
                    return
            time = get_optional_input(f"Time [{interview.time}]: ")
            link = get_optional_input(f"Link [{interview.link}]: ")
            notes = get_optional_input(f"Notes [{interview.notes}]: ")

            success, message = self.interview_manager.edit_interview(
                self.current_user.username, interview_id,
                date=date or None, time=time or None,
                link=link or None, notes=notes or None,
            )
            print(("\n[OK] " if success else "\n[Error] ") + message)
        except Exception as error:
            print(f"\n[Error] Could not edit interview: {error}")
        pause()

    def _cancel_interview(self):
        clear_screen()
        print_header("CANCEL INTERVIEW")
        try:
            self._view_interviews_brief()
            interview_id = get_valid_int("Enter Interview ID to cancel: ", min_value=1)
            success, message = self.interview_manager.cancel_interview(
                self.current_user.username, interview_id
            )
            print(("\n[OK] " if success else "\n[Error] ") + message)
        except Exception as error:
            print(f"\n[Error] Could not cancel interview: {error}")
        pause()

    def _complete_interview(self):
        clear_screen()
        print_header("MARK INTERVIEW AS COMPLETED")
        try:
            self._view_interviews_brief()
            interview_id = get_valid_int("Enter Interview ID: ", min_value=1)
            success, message = self.interview_manager.mark_completed(
                self.current_user.username, interview_id
            )
            print(("\n[OK] " if success else "\n[Error] ") + message)
        except Exception as error:
            print(f"\n[Error] Could not update interview: {error}")
        pause()

    def _view_interviews_brief(self):
        interviews = self.interview_manager.get_all_for_user(self.current_user.username)
        if not interviews:
            print("No interviews found.")
        for i in interviews:
            print(f"  ID {i.id}: {i.company_name} - {i.role} on {i.date} ({i.status})")
        print_line()

    # ======================================================================
    # INTERVIEW ROUNDS
    # ======================================================================

    def _round_menu(self):
        while True:
            clear_screen()
            print_header("INTERVIEW ROUNDS")
            print("1. Add Round to Interview")
            print("2. View Rounds")
            print("3. Update Round")
            print("4. Delete Round")
            print("5. Back")
            choice = input("\nEnter choice: ").strip()

            if choice == "1":
                self._add_round()
            elif choice == "2":
                self._view_rounds()
            elif choice == "3":
                self._update_round()
            elif choice == "4":
                self._delete_round()
            elif choice == "5":
                return
            else:
                print("Invalid choice.")
                pause()

    def _add_round(self):
        clear_screen()
        print_header("ADD INTERVIEW ROUND")
        try:
            self._view_interviews_brief()
            interview_id = get_valid_int("Enter Interview ID this round belongs to: ", min_value=1)
            interview = self.interview_manager.get_by_id(self.current_user.username, interview_id)
            if not interview:
                print("\n[Error] Interview not found.")
                pause()
                return

            round_name = get_choice_from_list("Round type:", ROUND_TYPES)
            date = get_valid_date("Round date (YYYY-MM-DD): ")
            duration = get_valid_int("Duration in minutes: ", min_value=1)
            result = get_choice_from_list("Result:", ROUND_RESULTS)
            feedback = get_optional_input("Feedback (optional): ")

            success, message, _ = self.round_manager.add_round(
                self.current_user.username, interview_id, round_name,
                date, duration, result, feedback
            )
            print(("\n[OK] " if success else "\n[Error] ") + message)
        except Exception as error:
            print(f"\n[Error] Could not add round: {error}")
        pause()

    def _view_rounds(self):
        clear_screen()
        print_header("INTERVIEW ROUNDS")
        rounds = self.round_manager.get_all_for_user(self.current_user.username)
        if not rounds:
            print("No interview rounds recorded yet.")
        for r in rounds:
            print_line()
            print(f"ID: {r.id} | Interview ID: {r.interview_id} | Round: {r.round_name}")
            print(f"Date: {r.date} | Duration: {r.duration_minutes} min | Result: {r.result}")
            if r.feedback:
                print(f"Feedback: {r.feedback}")
        pause()

    def _update_round(self):
        clear_screen()
        print_header("UPDATE INTERVIEW ROUND")
        try:
            self._view_rounds_brief()
            round_id = get_valid_int("Enter Round ID to update: ", min_value=1)
            round_obj = self.round_manager.get_by_id(self.current_user.username, round_id)
            if not round_obj:
                print("\n[Error] Round not found.")
                pause()
                return

            print("Leave a field blank to keep it unchanged.")
            date = get_optional_input(f"Date [{round_obj.date}]: ")
            result = get_optional_input(f"Result [{round_obj.result}] "
                                         f"(Pending/Passed/Failed): ")
            feedback = get_optional_input(f"Feedback [{round_obj.feedback}]: ")

            success, message = self.round_manager.update_round(
                self.current_user.username, round_id,
                date=date or None, result=result or None,
                feedback=feedback or None,
            )
            print(("\n[OK] " if success else "\n[Error] ") + message)
        except Exception as error:
            print(f"\n[Error] Could not update round: {error}")
        pause()

    def _delete_round(self):
        clear_screen()
        print_header("DELETE INTERVIEW ROUND")
        try:
            self._view_rounds_brief()
            round_id = get_valid_int("Enter Round ID to delete: ", min_value=1)
            if get_yes_no("Are you sure you want to delete this round?"):
                success, message = self.round_manager.delete_round(
                    self.current_user.username, round_id
                )
                print(("\n[OK] " if success else "\n[Error] ") + message)
            else:
                print("\nDeletion cancelled.")
        except Exception as error:
            print(f"\n[Error] Could not delete round: {error}")
        pause()

    def _view_rounds_brief(self):
        rounds = self.round_manager.get_all_for_user(self.current_user.username)
        if not rounds:
            print("No interview rounds recorded yet.")
        for r in rounds:
            print(f"  ID {r.id}: Interview {r.interview_id} - {r.round_name} ({r.result})")
        print_line()

    # ======================================================================
    # QUESTION TRACKER
    # ======================================================================

    def _question_menu(self):
        while True:
            clear_screen()
            print_header("QUESTION TRACKER")
            print("1. Add Question")
            print("2. View Questions")
            print("3. Edit Question")
            print("4. Delete Question")
            print("5. Search Questions")
            print("6. Back")
            choice = input("\nEnter choice: ").strip()

            if choice == "1":
                self._add_question()
            elif choice == "2":
                self._view_questions()
            elif choice == "3":
                self._edit_question()
            elif choice == "4":
                self._delete_question()
            elif choice == "5":
                self._search_questions()
            elif choice == "6":
                return
            else:
                print("Invalid choice.")
                pause()

    def _add_question(self):
        clear_screen()
        print_header("ADD QUESTION")
        try:
            company_name = get_non_empty_input("Company: ")
            role = get_non_empty_input("Role: ")
            round_name = get_choice_from_list("Round:", ROUND_TYPES)
            question_text = get_non_empty_input("Question: ")
            topic = get_non_empty_input("Topic: ")
            difficulty = get_choice_from_list("Difficulty:", DIFFICULTY_LEVELS)
            user_answer = get_optional_input("Your answer (optional): ")
            correct_answer = get_optional_input("Correct answer (optional): ")
            notes = get_optional_input("Notes (optional): ")

            success, message, _ = self.question_manager.add_question(
                self.current_user.username, company_name, role, round_name,
                question_text, topic, difficulty, user_answer,
                correct_answer, notes
            )
            print(("\n[OK] " if success else "\n[Error] ") + message)
        except Exception as error:
            print(f"\n[Error] Could not add question: {error}")
        pause()

    def _view_questions(self):
        clear_screen()
        print_header("MY QUESTIONS")
        questions = self.question_manager.get_all_for_user(self.current_user.username)
        self._print_questions(questions)
        pause()

    @staticmethod
    def _print_questions(questions):
        if not questions:
            print("No questions recorded yet.")
        for q in questions:
            print_line()
            print(f"ID: {q.id} | {q.company_name} - {q.role} | Round: {q.round_name}")
            print(f"Topic: {q.topic} | Difficulty: {q.difficulty}")
            print(f"Q: {q.question_text}")
            if q.user_answer:
                print(f"Your Answer   : {q.user_answer}")
            if q.correct_answer:
                print(f"Correct Answer: {q.correct_answer}")
            if q.notes:
                print(f"Notes: {q.notes}")

    def _edit_question(self):
        clear_screen()
        print_header("EDIT QUESTION")
        try:
            self._view_questions_brief()
            question_id = get_valid_int("Enter Question ID to edit: ", min_value=1)
            question = self.question_manager.get_by_id(self.current_user.username, question_id)
            if not question:
                print("\n[Error] Question not found.")
                pause()
                return

            print("Leave a field blank to keep it unchanged.")
            question_text = get_optional_input(f"Question [{question.question_text}]: ")
            topic = get_optional_input(f"Topic [{question.topic}]: ")
            user_answer = get_optional_input(f"Your answer [{question.user_answer}]: ")
            correct_answer = get_optional_input(f"Correct answer [{question.correct_answer}]: ")
            notes = get_optional_input(f"Notes [{question.notes}]: ")

            success, message = self.question_manager.edit_question(
                self.current_user.username, question_id,
                question_text=question_text or None, topic=topic or None,
                user_answer=user_answer or None,
                correct_answer=correct_answer or None,
                notes=notes or None,
            )
            print(("\n[OK] " if success else "\n[Error] ") + message)
        except Exception as error:
            print(f"\n[Error] Could not edit question: {error}")
        pause()

    def _delete_question(self):
        clear_screen()
        print_header("DELETE QUESTION")
        try:
            self._view_questions_brief()
            question_id = get_valid_int("Enter Question ID to delete: ", min_value=1)
            if get_yes_no("Are you sure you want to delete this question?"):
                success, message = self.question_manager.delete_question(
                    self.current_user.username, question_id
                )
                print(("\n[OK] " if success else "\n[Error] ") + message)
            else:
                print("\nDeletion cancelled.")
        except Exception as error:
            print(f"\n[Error] Could not delete question: {error}")
        pause()

    def _search_questions(self):
        clear_screen()
        print_header("SEARCH QUESTIONS")
        try:
            keyword = get_optional_input("Keyword (question text/topic, optional): ")
            company = get_optional_input("Company (optional): ")
            topic = get_optional_input("Topic (optional): ")
            difficulty = get_optional_input("Difficulty (Easy/Medium/Hard, optional): ")

            results = self.question_manager.search(
                self.current_user.username,
                keyword=keyword or None, company=company or None,
                topic=topic or None, difficulty=difficulty or None,
            )
            print()
            self._print_questions(results)
        except Exception as error:
            print(f"\n[Error] Search failed: {error}")
        pause()

    def _view_questions_brief(self):
        questions = self.question_manager.get_all_for_user(self.current_user.username)
        if not questions:
            print("No questions recorded yet.")
        for q in questions:
            short_text = q.question_text[:40] + ("..." if len(q.question_text) > 40 else "")
            print(f"  ID {q.id}: {short_text}")
        print_line()

    # ======================================================================
    # PERFORMANCE TRACKER
    # ======================================================================

    def _performance_menu(self):
        while True:
            clear_screen()
            print_header("PERFORMANCE TRACKER")
            print("1. Add Performance Rating")
            print("2. View My Performance Records")
            print("3. View Average Scores")
            print("4. Back")
            choice = input("\nEnter choice: ").strip()

            if choice == "1":
                self._add_performance()
            elif choice == "2":
                self._view_performance()
            elif choice == "3":
                self._view_average_performance()
            elif choice == "4":
                return
            else:
                print("Invalid choice.")
                pause()

    def _add_performance(self):
        clear_screen()
        print_header("ADD PERFORMANCE RATING")
        try:
            self._view_interviews_brief()
            interview_id = get_valid_int("Enter Interview ID to rate: ", min_value=1)
            interview = self.interview_manager.get_by_id(self.current_user.username, interview_id)
            if not interview:
                print("\n[Error] Interview not found.")
                pause()
                return

            technical = get_valid_int("Technical rating (1-10): ", min_value=1, max_value=10)
            communication = get_valid_int("Communication rating (1-10): ", min_value=1, max_value=10)
            confidence = get_valid_int("Confidence rating (1-10): ", min_value=1, max_value=10)
            problem_solving = get_valid_int("Problem-solving rating (1-10): ", min_value=1, max_value=10)
            remarks = get_optional_input("Remarks (optional): ")

            success, message, record = self.performance_manager.add_record(
                self.current_user.username, interview_id, interview.company_name,
                technical, communication, confidence, problem_solving, remarks
            )
            print(("\n[OK] " if success else "\n[Error] ") + message)
            if success:
                print(f"Overall Score: {record.overall_score}/10")
        except Exception as error:
            print(f"\n[Error] Could not save performance record: {error}")
        pause()

    def _view_performance(self):
        clear_screen()
        print_header("MY PERFORMANCE RECORDS")
        records = self.performance_manager.get_all_for_user(self.current_user.username)
        if not records:
            print("No performance records yet.")
        for r in records:
            print_line()
            print(f"ID: {r.id} | Interview ID: {r.interview_id} | Company: {r.company_name}")
            print(f"Technical: {r.technical_rating} | Communication: {r.communication_rating} | "
                  f"Confidence: {r.confidence_rating} | Problem-Solving: {r.problem_solving_rating}")
            print(f"Overall Score: {r.overall_score}/10")
            if r.remarks:
                print(f"Remarks: {r.remarks}")
        pause()

    def _view_average_performance(self):
        clear_screen()
        print_header("AVERAGE PERFORMANCE")
        averages = self.performance_manager.average_scores(self.current_user.username)
        if not averages:
            print("No performance data yet.")
        else:
            print(f"Average Technical      : {averages['technical']}/10")
            print(f"Average Communication  : {averages['communication']}/10")
            print(f"Average Confidence     : {averages['confidence']}/10")
            print(f"Average Problem-Solving: {averages['problem_solving']}/10")
            print(f"Average Overall Score  : {averages['overall']}/10")
        pause()

    # ======================================================================
    # SEARCH
    # ======================================================================

    def _search_menu(self):
        while True:
            clear_screen()
            print_header("SEARCH")
            print("1. Search Job Applications")
            print("2. Search Questions")
            print("3. Back")
            choice = input("\nEnter choice: ").strip()

            if choice == "1":
                self._search_applications()
            elif choice == "2":
                self._search_questions()
            elif choice == "3":
                return
            else:
                print("Invalid choice.")
                pause()

    def _search_applications(self):
        clear_screen()
        print_header("SEARCH JOB APPLICATIONS")
        try:
            company = get_optional_input("Company (optional): ")
            role = get_optional_input("Role (optional): ")
            status = get_optional_input("Status (optional): ")
            applied_date = get_optional_input("Applied date YYYY-MM-DD (optional): ")

            results = self.application_manager.search(
                self.current_user.username,
                company=company or None, role=role or None,
                status=status or None, applied_date=applied_date or None,
            )
            print()
            self._print_applications(results)
        except Exception as error:
            print(f"\n[Error] Search failed: {error}")
        pause()

    # ======================================================================
    # REPORTS
    # ======================================================================

    def _reports_menu(self):
        while True:
            clear_screen()
            print_header("REPORTS")
            print("1. Interview History")
            print("2. Company-wise Interview Summary")
            print("3. Monthly Interview Summary")
            print("4. Performance Summary")
            print("5. Frequently Asked Question Topics")
            print("6. Back")
            choice = input("\nEnter choice: ").strip()

            if choice == "1":
                self._report_interview_history()
            elif choice == "2":
                self._report_company_wise()
            elif choice == "3":
                self._report_monthly_summary()
            elif choice == "4":
                self._report_performance_summary()
            elif choice == "5":
                self._report_frequent_questions()
            elif choice == "6":
                return
            else:
                print("Invalid choice.")
                pause()

    def _report_interview_history(self):
        clear_screen()
        print_header("INTERVIEW HISTORY")
        history = self.report_manager.interview_history(self.current_user.username)
        self._print_interviews(history)
        pause()

    def _report_company_wise(self):
        clear_screen()
        print_header("COMPANY-WISE INTERVIEW SUMMARY")
        summary = self.report_manager.company_wise_summary(self.current_user.username)
        if not summary:
            print("No interview data yet.")
        for company, count in summary.items():
            print(f"{company}: {count} interview(s)")
        pause()

    def _report_monthly_summary(self):
        clear_screen()
        print_header("MONTHLY INTERVIEW SUMMARY")
        summary = self.report_manager.monthly_summary(self.current_user.username)
        if not summary:
            print("No interview data yet.")
        for month, count in summary.items():
            print(f"{month}: {count} interview(s)")
        pause()

    def _report_performance_summary(self):
        clear_screen()
        print_header("PERFORMANCE SUMMARY")
        summary = self.report_manager.performance_summary(self.current_user.username)
        if not summary:
            print("No performance data yet.")
        else:
            print(f"Average Technical      : {summary['technical']}/10")
            print(f"Average Communication  : {summary['communication']}/10")
            print(f"Average Confidence     : {summary['confidence']}/10")
            print(f"Average Problem-Solving: {summary['problem_solving']}/10")
            print(f"Average Overall Score  : {summary['overall']}/10")
        pause()

    def _report_frequent_questions(self):
        clear_screen()
        print_header("FREQUENTLY ASKED QUESTION TOPICS")
        topics = self.report_manager.frequently_asked_questions(self.current_user.username)
        if not topics:
            print("No question data yet.")
        for topic, count in topics:
            print(f"{topic}: asked {count} time(s)")
        pause()
