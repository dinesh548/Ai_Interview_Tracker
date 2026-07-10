"""
questions.py
------------
Handles the interview question tracker: every question a user was asked
(or is preparing for), which company/role/round it belongs to, its topic
and difficulty, the user's own answer, the correct answer, and notes.
"""

from storage import load_data, save_data, get_next_id

DIFFICULTY_LEVELS = ["Easy", "Medium", "Hard"]


class Question:
    """Represents a single interview question record."""

    def __init__(self, question_id, owner_username, company_name, role,
                 round_name, question_text, topic, difficulty,
                 user_answer="", correct_answer="", notes=""):
        self.id = question_id
        self.owner_username = owner_username
        self.company_name = company_name
        self.role = role
        self.round_name = round_name
        self.question_text = question_text
        self.topic = topic
        self.difficulty = difficulty
        self.user_answer = user_answer
        self.correct_answer = correct_answer
        self.notes = notes

    def to_dict(self):
        return {
            "id": self.id,
            "owner_username": self.owner_username,
            "company_name": self.company_name,
            "role": self.role,
            "round_name": self.round_name,
            "question_text": self.question_text,
            "topic": self.topic,
            "difficulty": self.difficulty,
            "user_answer": self.user_answer,
            "correct_answer": self.correct_answer,
            "notes": self.notes,
        }

    @staticmethod
    def from_dict(data):
        return Question(
            question_id=data.get("id"),
            owner_username=data.get("owner_username"),
            company_name=data.get("company_name"),
            role=data.get("role"),
            round_name=data.get("round_name"),
            question_text=data.get("question_text"),
            topic=data.get("topic", ""),
            difficulty=data.get("difficulty", "Medium"),
            user_answer=data.get("user_answer", ""),
            correct_answer=data.get("correct_answer", ""),
            notes=data.get("notes", ""),
        )


class QuestionManager:
    """Manages the collection of interview questions for all users."""

    FILE_NAME = "questions.json"

    def __init__(self):
        self.questions = self._load()

    def _load(self):
        return [Question.from_dict(r) for r in load_data(self.FILE_NAME)]

    def _save(self):
        return save_data(self.FILE_NAME, [q.to_dict() for q in self.questions])

    def get_all_for_user(self, username):
        return [q for q in self.questions if q.owner_username == username]

    def add_question(self, username, company_name, role, round_name,
                      question_text, topic, difficulty, user_answer="",
                      correct_answer="", notes=""):
        question = Question(
            question_id=get_next_id([q.to_dict() for q in self.questions]),
            owner_username=username,
            company_name=company_name,
            role=role,
            round_name=round_name,
            question_text=question_text,
            topic=topic,
            difficulty=difficulty,
            user_answer=user_answer,
            correct_answer=correct_answer,
            notes=notes,
        )
        self.questions.append(question)
        self._save()
        return True, "Question added successfully.", question

    def get_by_id(self, username, question_id):
        for q in self.questions:
            if q.id == question_id and q.owner_username == username:
                return q
        return None

    def edit_question(self, username, question_id, **fields):
        question = self.get_by_id(username, question_id)
        if not question:
            return False, "Question not found."

        for key, value in fields.items():
            if value is not None and hasattr(question, key):
                setattr(question, key, value)

        self._save()
        return True, "Question updated successfully."

    def delete_question(self, username, question_id):
        question = self.get_by_id(username, question_id)
        if not question:
            return False, "Question not found."

        self.questions = [q for q in self.questions if q.id != question_id]
        self._save()
        return True, "Question deleted successfully."

    def search(self, username, keyword=None, company=None, role=None,
               topic=None, difficulty=None):
        """Search a user's questions by keyword and/or specific fields."""
        results = self.get_all_for_user(username)

        if keyword:
            keyword_lower = keyword.lower()
            results = [
                q for q in results
                if keyword_lower in q.question_text.lower()
                or keyword_lower in q.topic.lower()
            ]
        if company:
            results = [q for q in results if company.lower() in q.company_name.lower()]
        if role:
            results = [q for q in results if role.lower() in q.role.lower()]
        if topic:
            results = [q for q in results if topic.lower() in q.topic.lower()]
        if difficulty:
            results = [q for q in results if q.difficulty.lower() == difficulty.lower()]

        return results

    def most_frequent_topics(self, username, top_n=5):
        """Return the most frequently occurring topics for a user's questions."""
        topic_counts = {}
        for q in self.get_all_for_user(username):
            if q.topic:
                topic_counts[q.topic] = topic_counts.get(q.topic, 0) + 1

        sorted_topics = sorted(topic_counts.items(), key=lambda item: item[1], reverse=True)
        return sorted_topics[:top_n]
