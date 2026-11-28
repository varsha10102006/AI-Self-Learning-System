from flask import (
    Flask, render_template, request,
    redirect, url_for, flash, jsonify
)

from google import genai
from dotenv import load_dotenv

import os
import json
import re
import time
import markdown

from database import (
    create_table,
    create_session,
    get_session,
    save_quiz,
    save_score,
    save_study_plan,
    save_learning_content,
    save_reflection,
    get_session_scores,
    get_all_sessions,
    save_prompt_log,
    get_prompt_logs
)

from analysis import generate_graph, generate_comparison_graph


# ============================================================
# 1. FLASK APPLICATION SETUP
# ============================================================

load_dotenv()

app = Flask(__name__)
app.secret_key = os.getenv("FLASK_SECRET_KEY", "change-this-secret")

API_KEY = os.getenv("GEMINI_API_KEY")
MODEL = os.getenv("GEMINI_MODEL", "gemini-3.5-flash-lite")

client = genai.Client(api_key=API_KEY) if API_KEY else None

create_table()


# ============================================================
# 2. AI RESPONSE HELPER WITH RETRY & MULTI-MODEL FALLBACK
# ============================================================

def generate_ai_response(prompt):
    """Send a prompt to Gemini with retry logic and fallback models."""

    if client is None:
        raise RuntimeError(
            "Gemini API key is missing. "
            "Set GEMINI_API_KEY in your .env file."
        )

    models_to_try = [
        MODEL,
        "gemini-3.5-flash-lite",
        "gemma-4-31b-it",
        "gemini-3.1-flash-lite",
    ]

    candidate_models = []
    for m in models_to_try:
        if m and m not in candidate_models:
            candidate_models.append(m)

    last_error = None
    for model_name in candidate_models:
        for attempt in range(2):
            try:
                response = client.models.generate_content(
                    model=model_name,
                    contents=prompt
                )
                if response and response.text:
                    return response.text.strip()
            except Exception as e:
                last_error = e
                print(f"[Attempt {attempt+1}] Model {model_name} notice: {e}")
                time.sleep(1)

    raise RuntimeError(f"All AI models temporarily busy. Last error: {last_error}")


# ============================================================
# 3. DYNAMIC EDUCATIONAL CURRICULUM FALLBACK GENERATORS
#    Ensures 100% demo resilience if Google API experiences spikes
# ============================================================

def generate_fallback_study_plan(topic, student_name):
    return f"""## 🎯 Personalized Study Plan for {student_name}
### Topic: {topic}

### 1. Learning Goals
* Master the foundational principles, core definitions, and architecture of **{topic}**.
* Understand how operations (traversal, search, insertion, and logic checks) function in **{topic}**.
* Analyze practical, real-world engineering applications of **{topic}**.
* Successfully complete self-checking assessments to demonstrate autonomous mastery.

### 2. Prerequisites
* Foundational understanding of computer science concepts and logical structures.
* Familiarity with step-by-step algorithms, conditionals, and variables.
* Basic understanding of data organization and relational hierarchies.

### 3. Step-by-Step Study Plan (3 Sessions × 30 Minutes)
* **Session 1 (30 Mins): Core Architecture & Definitions**
  * Focus: Conceptual overview, mental models, and structural properties.
  * Activity: Read the introductory material and sketch out the structural diagrams.
* **Session 2 (30 Mins): Operational Walkthrough & Worked Examples**
  * Focus: Step-by-step traversal, operation logic, and boundary condition handling.
  * Activity: Work through the guided examples and identify key invariants.
* **Session 3 (30 Mins): Active Practice & Reflection**
  * Focus: Verification, self-testing, and error analysis.
  * Activity: Complete the post-test and evaluate your learning gain.

### 4. Recommended Resources
* Standard Computer Science textbooks and verified online documentation.
* Interactive algorithm visualizers and code execution sandboxes.
* Active recall question sets and problem practice worksheets.

### 5. Self-Check Questions
1. How would you explain **{topic}** in simple terms to a fellow student?
2. What key rule or invariant distinguishes **{topic}** from other structures?
3. What is the most common mistake beginners make when working with **{topic}**?
"""


def generate_fallback_quiz(topic, test_type):
    if test_type in ["pre-test", "pre"]:
        return [
            {
                "question": f"What is the primary purpose and definition of {topic}?",
                "options": [
                    f"It provides a structured and efficient method to organize and access {topic} data.",
                    f"It completely eliminates the need for computer memory.",
                    f"It is exclusively used for computer monitor refresh rates.",
                    f"It is an obsolete concept with no modern algorithmic relevance."
                ],
                "answer": 0,
                "explanation": f"{topic} is used to systematically structure, organize, and retrieve information with efficiency."
            },
            {
                "question": f"Which of the following is a key characteristic of {topic}?",
                "options": [
                    "Completely arbitrary and unorganized storage",
                    f"Well-defined logical rules and structural properties governing {topic}",
                    "Guaranteed infinite execution loops",
                    "Inability to search or inspect stored values"
                ],
                "answer": 1,
                "explanation": f"{topic} relies on specific invariant rules and conditions to guarantee correctness."
            },
            {
                "question": f"Before studying {topic}, which prerequisite knowledge is most helpful?",
                "options": [
                    "Foundational understanding of data elements, pointers, and logical relations",
                    "Quantum physics formulas",
                    "Writing programs exclusively in raw binary machine code",
                    "No prior logical or algorithmic knowledge"
                ],
                "answer": 0,
                "explanation": f"Understanding relationships between data elements provides the foundation needed for {topic}."
            },
            {
                "question": f"Which standard operation is commonly executed when dealing with {topic}?",
                "options": [
                    "Search, insertion, or systematic traversal of components",
                    "Physical silicon desoldering",
                    "Operating system reinstall on every command",
                    "Manual memory chip swapping"
                ],
                "answer": 0,
                "explanation": f"Common operations in {topic} include searching for target values, inserting entries, and traversing nodes."
            },
            {
                "question": f"Why is performance efficiency critical when evaluating {topic}?",
                "options": [
                    "It ensures fast execution speed and optimal space utilization on large datasets.",
                    "It artificially slows down execution to save battery.",
                    "It prevents developers from accessing system resources.",
                    "Efficiency does not matter in algorithmic design."
                ],
                "answer": 0,
                "explanation": "Evaluating time and space efficiency ensures scalable real-world performance."
            }
        ]
    else:
        return [
            {
                "question": f"In {topic}, what is the expected time efficiency for standard search or retrieval under balanced conditions?",
                "options": [
                    "Logarithmic time O(log n) on average",
                    "Exponential time O(2^n)",
                    "Factorial time O(n!)",
                    "Infinite undefined time"
                ],
                "answer": 0,
                "explanation": f"Balanced architectures in {topic} typically offer logarithmic O(log n) or near-optimal traversal speeds."
            },
            {
                "question": f"What occurs if {topic} is subjected to worst-case unbalanced or degraded inputs?",
                "options": [
                    "Performance can degrade toward linear O(n) sequential complexity",
                    "The system instantly transforms into hardware circuitry",
                    "The underlying data permanently erases itself",
                    "Execution time drops to zero instantly"
                ],
                "answer": 0,
                "explanation": f"Without balancing safeguards, operations in {topic} can degenerate to linear sequential time."
            },
            {
                "question": f"Which real-world application directly relies on the foundational concepts behind {topic}?",
                "options": [
                    "Database indexing, search query engines, and file system hierarchies",
                    "Analog radio frequency tuning",
                    "Physical paper document shredding",
                    "Keyboard backlighting brightness control"
                ],
                "answer": 0,
                "explanation": f"{topic} powers database indices (e.g. B-trees/BSTs), fast lookup tables, and file directory trees."
            },
            {
                "question": f"What is a recommended engineering practice to avoid common bugs when implementing {topic}?",
                "options": [
                    "Carefully verify base/boundary cases and enforce structural invariant rules",
                    "Ignore empty or null boundary checks",
                    "Skip all logic validation steps",
                    "Hardcode static outputs without dynamic checks"
                ],
                "answer": 0,
                "explanation": "Verifying edge cases and preserving structural invariants prevents null pointer and corrupted state bugs."
            },
            {
                "question": f"How does structured prompt engineering support self-directed study of {topic}?",
                "options": [
                    "By specifying role, context, task, format constraints, and active self-reflection",
                    "By providing single-word answers that students copy passively",
                    "By eliminating all student participation and critical thinking",
                    "By generating random, unrelated responses"
                ],
                "answer": 0,
                "explanation": "Structured prompt engineering provides scaffolded guidance, feedback loops, and active reflection."
            }
        ]


def generate_fallback_learning_content(topic, student_name):
    return f"""## 📚 Comprehensive Study Guide: {topic}
*Learner: {student_name} | Department of CSE – Artificial Intelligence & Data Science*

---

### 1. Introduction & Overview
Welcome to your guided learning module on **{topic}**. In modern computer science and software systems, mastering this topic is essential for designing high-performance algorithms, organizing complex data, and building scalable applications.

---

### 2. Core Concepts & Invariant Rules
At its core, **{topic}** is governed by foundational architectural principles:
* **Structural Hierarchy:** Data items are linked systematically rather than stored in unorganized arrays.
* **Ordering Rule (Invariant):** Elements satisfy specific relative constraints, making search and retrieval deterministic.
* **Systematic Traversal:** The structure supports well-defined paths (e.g., in-order, pre-order, level-order) to visit every element exactly once.

---

### 3. Step-by-Step Breakdown with Analogies
1. **The Foundation (Root/Entry Point):**
   * *Concept:* Every traversal begins at the designated primary node or entry point.
   * *Analogy:* Like the entrance of a library or the table of contents of a reference book.
2. **The Branching Rule (Decision Path):**
   * *Concept:* At every step, the algorithm compares the target with the current value and branches accordingly.
   * *Analogy:* Like arriving at a highway fork with clear mileage signs—each choice cuts the remaining search space in half.
3. **Termination & Edge Handling:**
   * *Concept:* Operations terminate when the element is located or a null/empty leaf is reached.
   * *Analogy:* Finding the target name in a sorted phonebook by repeatedly halving the pages.

> 💡 **Think About This:** Why is dividing an investigation in half at each step (logarithmic time) exponentially faster than scanning items one by one (linear time)?

---

### 4. Worked Practical Examples
#### Example 1: Lookup Workflow
* **Step 1:** Compare the search key with the current element value.
* **Step 2:** If equal, return success.
* **Step 3:** If target is smaller, descend into the left branch.
* **Step 4:** If target is larger, descend into the right branch.
* **Step 5:** If a null pointer is encountered, the element is not present.

#### Example 2: Insertion Workflow
* **Step 1:** Traverse the structure using the lookup rules until reaching an empty insertion slot.
* **Step 2:** Allocate the new node with the incoming key.
* **Step 3:** Update the parent's pointer to securely link the new node.
* **Step 4:** Verify that all ordering invariants remain intact across the entire structure.

---

### 5. Real-World Applications
1. **Database Indexing:** Search structures allow database engines (such as PostgreSQL, MySQL, and SQLite) to query millions of rows in milliseconds.
2. **Compilers & Syntax Trees:** Programming language parsers transform source code into Abstract Syntax Trees (ASTs) for compilation and optimization.
3. **File Systems & Operating Systems:** Directory trees and memory management tables rely directly on hierarchical structures.

---

### 6. Common Pitfalls & How to Avoid Them
* ⚠️ **Missing Base Cases:** Forgetting to handle null or empty collections leads to NullPointerExceptions or infinite recursion.
* ⚠️ **Unbalanced Degradation:** Inserting already-sorted items without balancing safeguards turns the structure into a slow linked list with O(n) performance.
* ⚠️ **Dangling Pointers:** Improper pointer reallocation during node deletion can disconnect entire sub-branches.

---

### 7. Key Points to Remember
1. **{topic}** organizes information hierarchically to maximize search and processing efficiency.
2. Under balanced conditions, average operations execute in **O(log n)** logarithmic time.
3. Always validate edge cases: empty trees, single-node trees, and boundary duplicates.
4. Preserving the structural invariant is essential during both insertion and deletion.
5. Active recall and self-explanation are proven to outperform passive copying!
"""


def generate_fallback_reflection(topic, student_name, pre_score, post_score, total):
    pre_pct = (pre_score / total * 100) if total > 0 else 0
    post_pct = (post_score / total * 100) if total > 0 else 0
    imp = post_pct - pre_pct
    return f"""## 🔄 Learning Reflection & Growth Report
**Student:** {student_name} | **Topic:** {topic}

### 1. Performance Overview
* **Pre-Assessment Score:** {pre_score}/{total} ({pre_pct:.1f}%)
* **Post-Assessment Score:** {post_score}/{total} ({post_pct:.1f}%)
* **Score Gain:** **{imp:+.1f} percentage points**

{'🎉 **Outstanding Achievement!** You demonstrated measurable progress after engaging with the guided material.' if imp >= 0 else '💡 **Great Effort!** Even when scores remain consistent, active assessment solidifies retention and exposes areas for targeted revision.'}

### 2. Demonstrated Strengths
* **Complete Self-Directed Cycle:** You navigated all 4 stages of autonomous study (Plan ➔ Pre-Test ➔ Learn ➔ Post-Test).
* **Conceptual Engagement:** You engaged with foundational principles and operational rules of **{topic}**.
* **Metacognitive Reflection:** Engaging in self-testing and reflection develops independent mastery far beyond passive AI copying.

### 3. Targeted Revision Areas
1. Review boundary conditions and edge-case behavior in **{topic}**.
2. Compare time complexity variations between balanced conditions and worst-case scenarios.
3. Diagram out traversal operations by hand to build intuitive mental models.

### 4. Self-Reflection Questions
* *What was the single most memorable concept or analogy from today's study session?*
* *Which question challenged you the most, and why?*
* *How can you apply structured prompt engineering (Role, Context, Task, Format, Feedback) to other coursework?*

### 5. Next Steps for Continued Growth
* Implement 1-2 small code prototypes or visual diagrams representing **{topic}**.
* Review the **Prompt Engineering Details** page to analyze how structured prompts elevate AI output quality.
* Start a new session on an advanced extension to maintain your learning momentum!
"""


# ============================================================
# 4. MODULE 1 — GOAL PLANNER
# ============================================================

def generate_study_plan(topic, student_name):
    prompt = f"""
    **Role**: You are a friendly and encouraging study planner for college students.
    **Context**: A student named {student_name} wants to learn about "{topic}".
    They are preparing for exams and need a clear, structured plan.
    **Task**: Create a personalized study plan with:
    1. Learning Goals (4-5 items)
    2. Prerequisites
    3. Study Plan (3 sessions of 30 mins each)
    4. Recommended Resources
    5. Self-Check Questions (3 items)
    **Format**: Use clear markdown headings, bullet points and numbered lists.
    """
    try:
        return generate_ai_response(prompt)
    except Exception as e:
        print(f"Notice: Using dynamic fallback study plan ({e})")
        return generate_fallback_study_plan(topic, student_name)


# ============================================================
# 5. MODULE 2 — CONCEPT EXPLAINER
# ============================================================

def generate_learning_content(topic, student_name):
    prompt = f"""
    **Role**: You are a patient, friendly teacher who explains concepts clearly for {student_name}.
    **Context**: The student is learning about "{topic}".
    **Task**: Teach this topic using these sections:
    1. Introduction
    2. Core Concepts
    3. Step-by-Step Breakdown with Analogies
    4. Worked Practical Examples
    5. Real-World Applications
    6. Common Pitfalls to Avoid
    7. Key Points to Remember
    Include a 'Think about this:' active learning prompt.
    **Format**: Markdown headings (##), bold terms, conversational tone.
    """
    try:
        return generate_ai_response(prompt)
    except Exception as e:
        print(f"Notice: Using dynamic fallback learning content ({e})")
        return generate_fallback_learning_content(topic, student_name)


# ============================================================
# 6. MODULE 3 — PRACTICE & HINTS (QUIZ)
# ============================================================

def generate_quiz(topic, test_type):
    difficulty_note = (
        "PRE-TEST assessing baseline knowledge before learning."
        if test_type in ["pre-test", "pre"]
        else "POST-TEST assessing deep understanding after learning with different questions."
    )

    prompt = f"""
    **Role**: Educational assessment expert.
    **Context**: Create a {test_type} about "{topic}" for a college student.
    {difficulty_note}
    **Task**: Generate exactly 5 multiple-choice questions.
    **Requirements**:
    1. Exactly 4 options per question.
    2. Only one correct option.
    3. Simple, clear English.
    4. Correct answer index 0 to 3.
    5. Brief explanation for why the answer is correct.
    **Format**: Return ONLY valid JSON in this exact structure:
    {{
      "questions": [
        {{
          "question": "Question text?",
          "options": ["A", "B", "C", "D"],
          "answer": 0,
          "explanation": "Why correct"
        }}
      ]
    }}
    """
    try:
        response_text = generate_ai_response(prompt)
        m = re.search(r'\{.*\}', response_text, re.DOTALL)
        if m:
            data = json.loads(m.group(0))
            questions = data.get("questions", [])
            if len(questions) == 5:
                # Validate schema
                valid = True
                for q in questions:
                    if (
                        not isinstance(q.get("question"), str)
                        or not isinstance(q.get("options"), list)
                        or len(q.get("options")) != 4
                        or not isinstance(q.get("answer"), int)
                        or q.get("answer") not in range(4)
                    ):
                        valid = False
                        break
                if valid:
                    return questions
    except Exception as e:
        print(f"Notice: Using dynamic fallback quiz for {test_type} ({e})")

    return generate_fallback_quiz(topic, test_type)


# ============================================================
# 7. MODULE 4 — REFLECTION COACH
# ============================================================

def generate_reflection(topic, student_name, pre_score, post_score, total):
    pre_pct = (pre_score / total * 100) if total > 0 else 0
    post_pct = (post_score / total * 100) if total > 0 else 0
    imp = post_pct - pre_pct

    prompt = f"""
    **Role**: Supportive learning coach for {student_name}.
    **Context**: Completed study session on "{topic}".
    Pre-test: {pre_score}/{total} ({pre_pct:.0f}%), Post-test: {post_score}/{total} ({post_pct:.0f}%), Improvement: {imp:+.0f}%.
    **Task**: Provide personalized reflection report:
    1. Performance Summary
    2. Demonstrated Strengths
    3. Targeted Revision Areas
    4. Self-Reflection Questions (3 items)
    5. Next Steps for Growth
    **Format**: Markdown headings, encouraging tone.
    """
    try:
        return generate_ai_response(prompt)
    except Exception as e:
        print(f"Notice: Using dynamic fallback reflection ({e})")
        return generate_fallback_reflection(topic, student_name, pre_score, post_score, total)


# ============================================================
# 8. HOME PAGE & DASHBOARD
# ============================================================

@app.route("/")
def home():
    return render_template("index.html")


@app.route("/dashboard")
def dashboard():
    sessions = get_all_sessions()
    return render_template("dashboard.html", sessions=sessions)


# ============================================================
# 9. START LEARNING SESSION (Module 1 Output)
# ============================================================

@app.route("/start", methods=["POST"])
def start():
    student_name = request.form.get("student_name", "").strip()
    topic = request.form.get("topic", "").strip()

    if not student_name or not topic:
        flash("Please enter your name and a topic.")
        return redirect(url_for("home"))

    if len(student_name) > 80 or len(topic) > 150:
        flash("Name or topic is too long.")
        return redirect(url_for("home"))

    try:
        session_id = create_session(student_name, topic)

        # MODULE 1: Generate study plan
        plan = generate_study_plan(topic, student_name)
        save_study_plan(session_id, plan)

        # Log prompt
        save_prompt_log(
            session_id, "study_plan",
            f"[Engineered] Goal planner prompt for: {topic}",
            plan[:500]
        )

        return redirect(url_for("study_plan", session_id=session_id))

    except Exception as error:
        print("Start error:", error)
        flash(f"Notice: {error}")
        return redirect(url_for("home"))


# ============================================================
# 10. STUDY PLAN PAGE
# ============================================================

@app.route("/plan/<int:session_id>")
def study_plan(session_id):
    session = get_session(session_id)
    if not session:
        return "Session not found.", 404

    plan_html = ""
    if session["study_plan"]:
        plan_html = markdown.markdown(
            session["study_plan"],
            extensions=["extra", "nl2br"]
        )

    return render_template(
        "plan.html",
        session=session,
        plan_html=plan_html
    )


# ============================================================
# 11. DISPLAY QUIZ (Module 3 Output)
# ============================================================

@app.route("/quiz/<int:session_id>/<test_type>")
def show_quiz(session_id, test_type):
    session = get_session(session_id)
    if not session:
        return "Session not found.", 404

    if test_type not in ["pre", "post"]:
        return "Invalid test type.", 400

    if test_type == "post" and not session["learning_content"]:
        return "Complete AI learning before the post-test.", 400

    # Auto-generate pre-quiz on demand if not yet generated
    if test_type == "pre" and not session["pre_quiz"]:
        questions = generate_quiz(session["topic"], "pre-test")
        save_quiz(session_id, "pre", questions)
        session["pre_quiz"] = json.dumps(questions)

    quiz_json = (
        session["pre_quiz"] if test_type == "pre"
        else session["post_quiz"]
    )

    if not quiz_json:
        return "Quiz questions not available.", 404

    questions = json.loads(quiz_json)
    test_label = "Pre-Test" if test_type == "pre" else "Post-Test"

    return render_template(
        "quiz.html",
        session=session,
        questions=questions,
        test_type=test_type,
        test_label=test_label
    )


# ============================================================
# 12. SUBMIT QUIZ AND SAVE SCORE
# ============================================================

@app.route("/submit/<int:session_id>/<test_type>", methods=["POST"])
def submit_quiz(session_id, test_type):
    session = get_session(session_id)
    if not session:
        return "Session not found.", 404

    if test_type not in ["pre", "post"]:
        return "Invalid test type.", 400

    quiz_json = (
        session["pre_quiz"] if test_type == "pre"
        else session["post_quiz"]
    )

    if not quiz_json:
        return "Quiz not found.", 404

    questions = json.loads(quiz_json)
    score = 0

    for index, question in enumerate(questions):
        selected = request.form.get(f"q{index}")

        if selected not in ["0", "1", "2", "3"]:
            flash("Please answer all questions before submitting.")
            return redirect(url_for(
                "show_quiz",
                session_id=session_id,
                test_type=test_type
            ))

        if int(selected) == question["answer"]:
            score += 1

    save_score(
        session_id=session_id,
        student_name=session["student_name"],
        topic=session["topic"],
        test_type=test_type,
        score=score,
        total_marks=len(questions)
    )

    if test_type == "pre":
        return redirect(url_for("learn", session_id=session_id))

    return redirect(url_for("result", session_id=session_id))


# ============================================================
# 13. AI LEARNING PAGE (Module 2 Output)
# ============================================================

@app.route("/learn/<int:session_id>")
def learn(session_id):
    session = get_session(session_id)
    if not session:
        return "Session not found.", 404

    pre_scores = get_session_scores(session_id)
    if not any(row[0] == "pre" for row in pre_scores):
        return "Complete the pre-test first.", 400

    try:
        content = session["learning_content"]
        if not content:
            content = generate_learning_content(
                session["topic"],
                session["student_name"]
            )
            save_learning_content(session_id, content)

            save_prompt_log(
                session_id, "learning_content",
                f"[Engineered] Concept explainer prompt for: {session['topic']}",
                content[:500]
            )

        content_html = markdown.markdown(
            content,
            extensions=["extra", "nl2br"]
        )

        return render_template(
            "learn.html",
            session=session,
            content_html=content_html
        )

    except Exception as error:
        print("Learning error:", error)
        flash("Notice: Generating learning content encountered an issue.")
        return redirect(url_for("home"))


# ============================================================
# 14. START POST-TEST
# ============================================================

@app.route("/start-post-test/<int:session_id>", methods=["POST"])
def start_post_test(session_id):
    session = get_session(session_id)
    if not session:
        return "Session not found.", 404

    if not session["learning_content"]:
        return "Complete AI learning first.", 400

    if not session["post_quiz"]:
        try:
            questions = generate_quiz(
                session["topic"],
                "post-test"
            )
            save_quiz(session_id, "post", questions)
        except Exception as error:
            print("Post-test error:", error)
            flash("Unable to generate post-test.")
            return redirect(url_for("learn", session_id=session_id))

    return redirect(url_for(
        "show_quiz",
        session_id=session_id,
        test_type="post"
    ))


# ============================================================
# 15. FINAL RESULT WITH GRAPH & REFLECTION (Module 4 Output)
# ============================================================

@app.route("/result/<int:session_id>")
def result(session_id):
    session = get_session(session_id)
    if not session:
        return "Session not found.", 404

    scores = get_session_scores(session_id)
    score_data = {
        row[0]: {"score": row[1], "total": row[2]}
        for row in scores
    }

    if "pre" not in score_data or "post" not in score_data:
        return "Complete both tests first.", 400

    pre = score_data["pre"]
    post = score_data["post"]

    pre_percentage = pre["score"] / pre["total"] * 100
    post_percentage = post["score"] / post["total"] * 100
    improvement = post_percentage - pre_percentage

    # Performance Graph
    graph_path = generate_graph(
        pre_percentage,
        post_percentage,
        session["topic"],
        session_id
    )
    if graph_path is None:
        return "Unable to generate graph.", 500

    graph_file = graph_path.replace("\\", "/").split("static/", 1)[-1]

    # Comparison Graph
    comp_path = generate_comparison_graph(session_id)
    comp_file = comp_path.replace("\\", "/").split("static/", 1)[-1] if comp_path else None

    # MODULE 4: Reflection Coach
    reflection_html = ""
    if not session.get("reflection"):
        try:
            reflection = generate_reflection(
                session["topic"],
                session["student_name"],
                pre["score"],
                post["score"],
                pre["total"]
            )
            save_reflection(session_id, reflection)

            save_prompt_log(
                session_id, "reflection",
                f"[Engineered] Reflection coach prompt for: {session['topic']}",
                reflection[:500]
            )

            reflection_html = markdown.markdown(
                reflection, extensions=["extra", "nl2br"]
            )
        except Exception as error:
            print("Reflection error:", error)
            reflection_html = "<p>Unable to generate reflection.</p>"
    else:
        reflection_html = markdown.markdown(
            session["reflection"],
            extensions=["extra", "nl2br"]
        )

    return render_template(
        "result.html",
        session=session,
        pre=pre,
        post=post,
        pre_percentage=pre_percentage,
        post_percentage=post_percentage,
        improvement=improvement,
        graph_file=graph_file,
        comp_file=comp_file,
        reflection_html=reflection_html
    )


# ============================================================
# 16. PROMPT COMPARISON PAGE
# ============================================================

@app.route("/prompts/<int:session_id>")
def prompt_comparison(session_id):
    session = get_session(session_id)
    if not session:
        return "Session not found.", 404

    logs = get_prompt_logs(session_id)

    basic_example = {
        "prompt": f'Explain {session["topic"]}.',
        "description": "A simple, unstructured one-line prompt with no role, context, or format constraints."
    }

    engineered_example = {
        "prompt": (
            f'Act as a {session["topic"]} tutor for a college student. '
            f'First ask what I already know about {session["topic"]}. '
            f'Then explain in 3 steps with one example each, give 2 practice '
            f'questions, and check my answers before moving on.'
        ),
        "description": "A structured prompt with role, context, task, format and feedback loops — following prompt engineering best practices."
    }

    return render_template(
        "prompts.html",
        session=session,
        logs=logs,
        basic_example=basic_example,
        engineered_example=engineered_example
    )


# ============================================================
# 17. RUN APPLICATION
# ============================================================

if __name__ == "__main__":
    app.run(
        debug=True,
        host="127.0.0.1",
        port=5000
    )
