# AI Self-Learning System

## Improving Autonomous Student Learning Through Prompt Engineering Using Generative AI

> **Department of CSE – AI & Data Science | Sapthagiri NPS University**

---

## Project Overview

This project demonstrates how **prompt engineering** can improve autonomous student learning when using **Generative AI** (Google Gemini). Instead of letting students type vague, one-line prompts and copy-paste AI answers, this system uses a **structured prompt framework** with role, context, task, format and feedback to guide independent study.

### Core Idea

```
Basic prompt:    "Explain binary search trees."
                 → Generic, passive output

Engineered prompt: "Act as a DSA tutor for a 2nd-year CSE student.
                    First ask what I know. Then explain in 3 steps
                    with examples, give practice questions, and
                    check my answers."
                 → Structured, active learning
```

---

## System Architecture

```
Student Query → Prompt Builder → Generative AI → Study Output

1. PLAN     → Goal and study-plan prompts (role, topic, level)
2. PRACTISE → Explain, quiz and hint prompts (step by step)
3. REFLECT  → Self-check prompts (what I learned, what to revise)

Reflection feeds the next planning cycle ↺
```

---

## Four Modules

| Module | Name | Purpose |
|--------|------|---------|
| 1 | **Goal Planner** | Generates learning goals, prerequisites and a structured study plan |
| 2 | **Concept Explainer** | AI teaches the topic with examples, analogies, and active learning prompts |
| 3 | **Practice & Hints** | Pre-test and post-test quizzes that test understanding, not memorization |
| 4 | **Reflection Coach** | Personalized performance feedback, self-check questions, and next steps |

---

## User Flow

```
Home Page
  ↓ Enter name & topic
Study Plan (Module 1)
  ↓ View AI-generated goals
Pre-Test (Module 3)
  ↓ 5 MCQ questions
AI Learning (Module 2)
  ↓ Structured concept teaching
Post-Test (Module 3)
  ↓ 5 MCQ questions
Results & Reflection (Module 4)
  ↓ Graphs + performance analysis + reflection
Prompt Comparison Page
  → Basic vs Engineered prompt demonstration
```

---

## Technology Stack

| Category | Technology |
|----------|------------|
| **Language** | Python 3.10+ |
| **Web Framework** | Flask |
| **AI Model** | Google Gemini API (gemini-2.5-flash) |
| **Database** | SQLite3 |
| **Graphs** | Matplotlib |
| **Frontend** | HTML5, CSS3, Jinja2 templates |
| **Libraries** | google-genai, python-dotenv, markdown |

---

## Project Structure

```
AI_Self_Learning_System/
├── app.py                  # Main Flask application (all routes & modules)
├── database.py             # SQLite database operations
├── analysis.py             # Graph generation (matplotlib)
├── requirements.txt        # Python dependencies
├── .env                    # API key configuration
│
├── templates/
│   ├── base.html           # Base template with navbar & footer
│   ├── index.html          # Home page with form
│   ├── plan.html           # Study plan page (Module 1)
│   ├── quiz.html           # Quiz page for pre/post test (Module 3)
│   ├── learn.html          # AI learning content (Module 2)
│   ├── result.html         # Results with graphs & reflection (Module 4)
│   ├── dashboard.html      # Session history dashboard
│   └── prompts.html        # Prompt engineering comparison page
│
├── static/
│   ├── style.css           # Complete stylesheet
│   └── graphs/             # Auto-generated performance graphs
│
└── student_scores.db       # SQLite database (auto-created)
```

---

## Setup & Run Instructions

### 1. Install Dependencies

```bash
pip install -r requirements.txt
```

### 2. Configure API Key

Edit the `.env` file and set your Gemini API key:

```
GEMINI_API_KEY=your-api-key-here
GEMINI_MODEL=gemini-2.5-flash
FLASK_SECRET_KEY=your-secret-key
```

### 3. Run the Application

```bash
python app.py
```

### 4. Open in Browser

```
http://127.0.0.1:5000
```

---

## Prompt Engineering Framework

Every AI prompt in this system follows a 5-part structure:

| Component | Description | Example |
|-----------|-------------|---------|
| **Role** | Who the AI acts as | "You are a friendly study planner" |
| **Context** | Student info & situation | "Student Varsha wants to learn about Water Cycle" |
| **Task** | Specific instructions | "Create a study plan with 4-5 learning goals" |
| **Format** | Output structure | "Use headings, bullet points, numbered lists" |
| **Feedback** | Active learning elements | "Include self-check questions" |

---

## Database Schema

### learning_sessions
| Column | Type | Description |
|--------|------|-------------|
| id | INTEGER | Auto-increment primary key |
| student_name | TEXT | Student's name |
| topic | TEXT | Learning topic |
| pre_quiz | TEXT | Pre-test questions (JSON) |
| post_quiz | TEXT | Post-test questions (JSON) |
| study_plan | TEXT | AI-generated study plan |
| learning_content | TEXT | AI-generated teaching content |
| reflection | TEXT | AI-generated reflection |
| created_at | TEXT | ISO timestamp |

### student_scores
| Column | Type | Description |
|--------|------|-------------|
| id | INTEGER | Auto-increment primary key |
| session_id | INTEGER | FK to learning_sessions |
| student_name | TEXT | Student's name |
| topic | TEXT | Learning topic |
| test_type | TEXT | "pre" or "post" |
| score | INTEGER | Questions answered correctly |
| total_marks | INTEGER | Total questions |
| created_at | TEXT | ISO timestamp |

### prompt_logs
| Column | Type | Description |
|--------|------|-------------|
| id | INTEGER | Auto-increment primary key |
| session_id | INTEGER | FK to learning_sessions |
| prompt_type | TEXT | Type (study_plan, learning_content, reflection) |
| prompt_text | TEXT | The engineered prompt used |
| response_text | TEXT | AI response (truncated) |
| created_at | TEXT | ISO timestamp |

---

## References

1. J. White et al., "A prompt pattern catalog to enhance prompt engineering with ChatGPT," arXiv:2302.11382, 2023.
2. E. Kasneci et al., "ChatGPT for good? On opportunities and challenges of large language models for education," Learn. Individ. Differ., vol. 103, 2023.
3. P. Denny et al., "Prompt Problems: A new programming exercise for the generative AI era," Proc. SIGCSE 2024, pp. 296–302.
4. M. Kazemitabaar et al., "CodeAid: Evaluating a classroom deployment of an LLM-based programming assistant," Proc. CHI 2024.
5. B. J. Zimmerman, "Becoming a self-regulated learner: An overview," Theory Into Pract., vol. 41, no. 2, pp. 64–70, 2002.
6. J. Wei et al., "Chain-of-thought prompting elicits reasoning in large language models," Adv. Neural Inf. Process. Syst., vol. 35, 2022.
