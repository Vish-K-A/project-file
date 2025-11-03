AI Interviewer 🤖
AI Interviewer is a web application, built with Django and PostgreSQL, designed to streamline and automate the initial technical screening process. Hiring managers can create custom interview outlines based on specific job skills, and candidates can take AI-driven interviews that generate detailed feedback and summaries.

✨ Key Features
For HR Professionals:

Create Custom Interviews: Define job roles, descriptions, and evaluation criteria.

Dynamic Skill Selection: Select from a pre-defined list of technical skills (e.g., Python, React, SQL) to build a tailored interview.

Review Candidate Results: View a dashboard of completed interviews, including AI-generated summaries, skill-by-skill analysis, and full transcripts.

For Candidates:

Interactive Sessions: Engage in a realistic, turn-by-turn interview with an AI.

Dashboard: View available interviews and track completed sessions.

Core Technology:

Dynamic Question Generation: Uses a Generative AI (Gemini) to create relevant, role-specific questions on the fly.

AI-Powered Summaries: Analyzes the entire interview transcript to provide a final rating and a concise summary for hiring managers.

🛠️ Tech Stack
Backend: Python, Django

Database: PostgreSQL

Frontend: Django Templates, HTML, CSS, JavaScript

Version Control: Git & GitHub

🚀 Setup and Installation
Follow these steps to set up and run the project on your local machine.

1. Prerequisites
Python 3.10+

Git

PostgreSQL (running locally or on a server)

2. Local Setup
Clone the repository:

Bash

git clone https://github.com/Vish-K-A/project-file.git
cd project-file
Create and activate a virtual environment:

Bash

# On Windows (Git Bash)
python -m venv venv
source venv/Scripts/activate

# On macOS/Linux
python3 -m venv venv
source venv/bin/activate
Install dependencies:

Bash

pip install -r requirements.txt
Set up the PostgreSQL Database:

Open pgAdmin and create a new database (e.g., ai_interviewer_db).

Create a new Login/Role (e.g., ai_interviewer_user) with a secure password. Make sure it has "Can log in" privileges.

Make this new user the "Owner" of the ai_interviewer_db database.

Configure Environment Settings:

Go to ai_interviewer/settings.py.

Update the DATABASES section with your PostgreSQL credentials:

Python

DATABASES = {
    'default': {
        'ENGINE': 'django.db.backends.postgresql',
        'NAME': 'ai_interviewer_db',  # Your DB name
        'USER': 'ai_interviewer_user', # Your user
        'PASSWORD': 'your_password',    # Your password
        'HOST': 'localhost',
        'PORT': '5432',
    }
}
Run migrations:

This will create all the necessary tables in your new database.

Bash

python manage.py migrate
Load Initial Data (Important!)

By default, the "Skills" table is empty. To populate it, run this command to load the included data snapshot:

Bash

python manage.py loaddata datadump.json
(Alternatively, you can skip this step and manually add skills in the admin panel.)

Create your own superuser:

You will need this to access the admin panel (/admin).

Bash

python manage.py createsuperuser
Run the server:

Bash

python manage.py runserver
You can now access the application at http://127.0.0.1:8000/.