"""Test the full app flow end-to-end."""
import requests

s = requests.Session()
base = "http://127.0.0.1:5000"

# 1. Test Home Page
r = s.get(base + "/")
print("=== 1. HOME PAGE ===")
print(f"Status: {r.status_code}")
has_form = "student_name" in r.text
has_modules = "Goal Planner" in r.text
print(f"Contains form: {has_form}")
print(f"Contains 4 modules: {has_modules}")
print()

# 2. Test Dashboard (empty)
r = s.get(base + "/dashboard")
print("=== 2. DASHBOARD ===")
print(f"Status: {r.status_code}")
print(f"Page loads: {'Dashboard' in r.text}")
print()

# 3. Start a session (this calls Gemini API — may take time)
print("=== 3. STARTING SESSION (calling Gemini API...) ===")
r = s.post(base + "/start", data={
    "student_name": "Varsha",
    "topic": "Binary Search Trees"
}, allow_redirects=True, timeout=120)
print(f"Status: {r.status_code}")
print(f"Final URL: {r.url}")

if r.status_code == 200 and "/plan/" in r.url:
    print("SUCCESS: Redirected to study plan page!")
    has_plan = "Study Plan" in r.text or "Goal Planner" in r.text
    print(f"Contains study plan: {has_plan}")
elif "Unable to start" in r.text:
    print("ERROR: Flash message found - API issue")
    # Print error details
    import re
    errors = re.findall(r'alert-error.*?>(.*?)</div>', r.text, re.DOTALL)
    for e in errors:
        print(f"  Error: {e.strip()}")
else:
    print(f"Unexpected page. URL: {r.url}")
    # Print first 500 chars
    print(r.text[:500])
print()

# If we got to the plan page, continue the flow
if "/plan/" in r.url:
    # Extract session_id from URL
    session_id = r.url.split("/plan/")[1].rstrip("/")
    print(f"Session ID: {session_id}")

    # 4. Go to pre-test
    print("=== 4. PRE-TEST PAGE ===")
    r = s.get(f"{base}/quiz/{session_id}/pre")
    print(f"Status: {r.status_code}")
    has_questions = "question-card" in r.text
    print(f"Contains questions: {has_questions}")
    print()

    # 5. Submit pre-test (answer all A)
    print("=== 5. SUBMITTING PRE-TEST ===")
    r = s.post(f"{base}/submit/{session_id}/pre", data={
        "q0": "0", "q1": "0", "q2": "0", "q3": "0", "q4": "0"
    }, allow_redirects=True, timeout=120)
    print(f"Status: {r.status_code}")
    print(f"Final URL: {r.url}")
    if "/learn/" in r.url:
        print("SUCCESS: Redirected to learning page!")
        has_content = "Concept Explainer" in r.text or "AI Learning" in r.text
        print(f"Contains AI content: {has_content}")
    print()

    # 6. Start post-test (this generates post-test questions)
    print("=== 6. STARTING POST-TEST (calling Gemini API...) ===")
    r = s.post(f"{base}/start-post-test/{session_id}",
               allow_redirects=True, timeout=120)
    print(f"Status: {r.status_code}")
    print(f"Final URL: {r.url}")
    if "/quiz/" in r.url and "/post" in r.url:
        print("SUCCESS: Redirected to post-test!")
        has_questions = "question-card" in r.text
        print(f"Contains questions: {has_questions}")
    print()

    # 7. Submit post-test
    print("=== 7. SUBMITTING POST-TEST ===")
    r = s.post(f"{base}/submit/{session_id}/post", data={
        "q0": "0", "q1": "0", "q2": "0", "q3": "0", "q4": "0"
    }, allow_redirects=True, timeout=120)
    print(f"Status: {r.status_code}")
    print(f"Final URL: {r.url}")
    if "/result/" in r.url:
        print("SUCCESS: Redirected to results page!")
        has_graph = "graph-img" in r.text
        has_reflection = "Reflection Coach" in r.text
        has_scores = "score-card" in r.text
        print(f"Contains graph: {has_graph}")
        print(f"Contains reflection: {has_reflection}")
        print(f"Contains scores: {has_scores}")
    print()

    # 8. Check prompt comparison page
    print("=== 8. PROMPT COMPARISON PAGE ===")
    r = s.get(f"{base}/prompts/{session_id}")
    print(f"Status: {r.status_code}")
    has_comparison = "Basic Prompt" in r.text and "Engineered Prompt" in r.text
    has_framework = "Role" in r.text and "Context" in r.text
    print(f"Contains comparison: {has_comparison}")
    print(f"Contains framework: {has_framework}")
    print()

    # 9. Check dashboard again (should have data)
    print("=== 9. DASHBOARD (with data) ===")
    r = s.get(f"{base}/dashboard")
    print(f"Status: {r.status_code}")
    has_data = "Varsha" in r.text and "Binary Search Trees" in r.text
    print(f"Contains session data: {has_data}")
    print()

print("=== ALL TESTS COMPLETE ===")
