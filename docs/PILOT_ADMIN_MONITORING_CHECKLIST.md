# OpportunityAI 14-Day College Pilot — Administrator Monitoring Checklist

This operational guide provides college administrators and pilot lead instructors with procedures for tracking cohort health, monitoring daily learning velocity, rapidly unblocking stuck students, and reviewing 9-dimension feedback throughout the **14-day college pilot**.

---

## 1. Pilot Administrator Daily Cadence

| Time of Day | Monitoring Action | Target Metric / Threshold |
| :--- | :--- | :--- |
| **Morning (09:00)** | Inspect Cohort Overview (`/admin/pilot/cohort-overview`) | Check overnight registrations & active count |
| **Midday (13:00)** | Triage Stuck Students Alert list | Identify students with $\ge 3$ failed attempts |
| **Evening (18:00)** | Review Daily Feedback Scores & Tech Issues | Ensure satisfaction score $\ge 4.0 / 5.0$ (80%) |
| **Night (21:00)** | Daily Progress Log & Inactive Student Nudge | Nudge students inactive for $> 24$ hours |

---

## 2. Using the Admin Pilot Monitoring API

Administrators have access to real-time telemetry endpoints protected by role-based access control (`college_admin` or `head_admin`):

### 2.1. Cohort Overview Endpoint
```http
GET /admin/pilot/cohort-overview
Authorization: Bearer <admin_token>
```
**Key Response Fields:**
- `cohort_summary.total_students`: Total enrolled pilot learners.
- `cohort_summary.active_students`: Students active in the last 7 days.
- `cohort_summary.stuck_students_count`: Current count of learners needing intervention.
- `cohort_summary.domain_distribution`: Real-time breakdown across Python, Java, Full Stack, and Data Analyst tracks.
- `cohort_summary.average_feedback`: Aggregated averages across all 7 numeric dimensions:
  - `lesson_clarity`
  - `topic_difficulty`
  - `practical_usefulness`
  - `task_difficulty`
  - `hints_quality`
  - `evaluation_feedback_quality`
  - `concept_confidence`
- `recent_technical_problems`: Real-time log of student-reported runtime or platform bugs.

---

## 3. Protocol for Identifying & Unblocking Stuck Students

A student is automatically flagged as `is_stuck = True` under two explicit conditions:
1. **Multiple Task Failures:** The student has logged **$\ge 3$ consecutive failed attempts** on any single practical task.
2. **Prolonged Inactivity:** The student has been **inactive for $> 2$ days** while tasks remain pending in their active curriculum.

### Step-by-Step Unblocking Action:
1. **Identify the Task:** Inspect `stuck_reason` in the student summary (e.g., `Stuck on Task #3 with 4 failed attempts`).
2. **Review Student Submission:** Check the student's latest submitted code and auto-grader stderr in `student_task_attempts`.
3. **Diagnose the Gap:**
   - *Syntax / Typo:* Guide the student to inspect error line numbers.
   - *Algorithmic Misconception:* Direct the student to unlock Hint 1 and Hint 2, or review the day's visualizer.
   - *Modality Specifics (e.g., SQL/Spreadsheet):* Ensure the student is formatting formulas or SQL queries without surrounding markdown backticks.
4. **Conduct 1:1 Intervention:** Send a direct message or host a 5-minute sync with the student to walk through the problem statement requirements.

---

## 4. Student Feedback & Quality Thresholds

OpportunityAI institutional quality target is **$\ge 80\%$ satisfaction (average $\ge 4.0 / 5.0$)** across all learning dimensions:

| Dimension | Target Score | Action if Below Target (< 3.8) |
| :--- | :--- | :--- |
| **Lesson Clarity** | $\ge 4.0$ | Schedule faculty office hour to clarify theoretical concepts. |
| **Practical Usefulness** | $\ge 4.0$ | Connect the day's topic to real-world corporate engineering scenarios. |
| **Task Difficulty** | $2.5 - 3.8$ | If $> 4.2$, task is too difficult; check if students are utilizing hints. |
| **Hints Quality** | $\ge 4.0$ | Review hint clarity for the specific task and adjust scaffolding. |
| **Auto-Grader Feedback** | $\ge 4.0$ | Inspect diff feedback messages to ensure clear test failure explanations. |
| **Concept Confidence** | $\ge 4.0$ | Assign supplementary practice drills for low-confidence topics. |

---

## 5. Security & Isolation Verification Checklist

Before and during the pilot, verify:
- [x] **FDE Track Blocked:** Confirm that student attempts to access Domain 5 (Forward Deployed Engineer) return `HTTP 400 Bad Request`.
- [x] **Student Data Isolation:** Verify that students can only inspect and submit their own attempts and feedback.
- [x] **Admin RBAC Guard:** Confirm that student accounts receive `HTTP 403 Forbidden` if attempting to query `/admin/pilot/*`.
- [x] **Zero Solution Leakage:** Verify that unsubmitted tasks do not expose `reference_solution` in response payloads.
- [x] **Database Safety:** Ensure live database modifications are only executed under authorized administrative transactions with automated backups.
