# AI Interview Tracker (Core Python)

##  Project Overview

**AI Interview Tracker** is a console-based application built entirely with **Core Python**. It helps users organize and track their job applications, interview schedules, interview rounds, questions asked, feedback, and overall interview performance.

The project is designed to demonstrate strong Python programming skills using Object-Oriented Programming (OOP), file handling, JSON data storage, modular programming, and exception handling—without using any external frameworks or libraries.

---

##  Features

### 👤 User Management

* User registration
* User login
* Update profile
* Change password

### 🏢 Company Management

* Add company
* View company details
* Update company
* Delete company

### 💼 Job Application Tracking

* Add new job application
* Track application status
* Update application details
* Delete application

Application Status:

* Applied
* Shortlisted
* Interview Scheduled
* Rejected
* Offer Received
* Joined

### 📅 Interview Management

* Schedule interviews
* Edit interview details
* Cancel interviews
* Mark interviews as completed

### 📋 Interview Rounds

Track multiple interview rounds:

* Aptitude
* Coding
* Technical
* Managerial
* HR

### ❓ Question Tracker

Store interview questions with:

* Company
* Role
* Round
* Topic
* Difficulty
* User Answer
* Expected Answer
* Notes

### 📊 Performance Tracker

Track interview performance using:

* Technical Rating
* Communication Rating
* Confidence Rating
* Problem Solving Rating
* Overall Score

### 📈 Dashboard

Display:

* Total Applications
* Total Interviews
* Upcoming Interviews
* Completed Interviews
* Selected Interviews
* Rejected Interviews
* Success Rate

### 🔍 Search

Search by:

* Company
* Role
* Status
* Date
* Topic

### 📄 Reports

Generate reports for:

* Interview History
* Company-wise Interviews
* Monthly Summary
* Performance Summary
* Frequently Asked Questions

---

## 🛠️ Technologies Used

* Python 3.x
* Object-Oriented Programming (OOP)
* JSON
* File Handling
* Exception Handling

**No external libraries or frameworks are used.**

---

## 📁 Project Structure

```text
AI_Interview_Tracker/
│
├── main.py
├── menu.py
├── user.py
├── company.py
├── application.py
├── interview.py
├── rounds.py
├── questions.py
├── performance.py
├── reports.py
├── storage.py
├── utils.py
│
├── data/
│   ├── users.json
│   ├── companies.json
│   ├── applications.json
│   ├── interviews.json
│   ├── rounds.json
│   ├── questions.json
│   └── reports.json
│
└── README.md
```

---

## 🚀 Getting Started

### Prerequisites

* Python 3.10 or later

### Clone the Repository

```bash
git clone https://github.com/your-username/AI_Interview_Tracker.git
```

### Navigate to the Project

```bash
cd AI_Interview_Tracker
```

### Run the Application

```bash
python main.py
```

---

## 🎯 Learning Objectives

This project demonstrates:

* Core Python programming
* Object-Oriented Programming (OOP)
* Modular project design
* CRUD operations
* JSON-based data storage
* File handling
* Exception handling
* Input validation
* Menu-driven application development

---

## 📌 Future Improvements

* Export reports to PDF or CSV
* Email notifications
* Data visualization
* User roles (Admin/User)
* Password hashing
* Backup and restore functionality
* AI-powered interview feedback
* REST API version using FastAPI or Flask

---

## 🤝 Contributing

Contributions are welcome. Feel free to fork the repository, create a new branch, and submit a pull request with improvements or bug fixes.

---

## 📄 License

This project is released under the MIT License. You are free to use, modify, and distribute it for educational and personal purposes.

---

## 👨‍💻 Author

Developed by **Dinesh Tellamekala** as a backend-focused Core Python project to strengthen Python programming, software design, and interview preparation skills.
