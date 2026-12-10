# OpportunityAI 14-Day College Pilot — Student Onboarding Guide

Welcome to the **OpportunityAI 14-Day Pilot Program**! Over the next two weeks, you will build rigorous, industry-grade software engineering and data analytics skills through structured daily micro-learning, interactive visualizers, sandboxed coding tasks, and capstone builds.

---

## 1. Quick Start Checklist

| Step | Action | Time | Output |
| :--- | :--- | :--- | :--- |
| **Step 1** | Create your pilot account with your **College Invite Code** | 2 mins | Registered account |
| **Step 2** | Complete onboarding & select domain track | 3 mins | Active curriculum enrolled |
| **Step 3** | Complete Day 1 concepts & quick checks | 30 mins | Day 1 knowledge mastered |
| **Step 4** | Solve Day 1 practical task in code sandbox | 25 mins | Passing auto-graded attempt |
| **Step 5** | Submit daily 9-dimension feedback | 3 mins | Feedback recorded |

---

## 2. Account Registration & Domain Track Selection

1. Navigate to the platform at `http://localhost:3000` (or your institution's pilot deployment URL).
2. Click **Get Started** or **Sign Up**.
3. Complete the registration form with the following required fields:
   - **Full Name:** Your complete student name as registered with your college.
   - **College Email:** Your official student email address.
   - **Password:** Minimum of 8 characters (including upper/lowercase and numbers).
   - **College Invite Code:** Enter your institution's assigned active invite code (e.g., `CAMPUS-2026`). 
     > ⚠️ **Important:** The invite code links your account to your college's pilot cohort and unlocks curriculum access. Registration will fail if this code is omitted or invalid. If you do not have your code, obtain it from your pilot lead instructor before registering.
   - **Academic Data Sharing Consent:** Check the mandatory consent box acknowledging that daily learning telemetry, task scores, and feedback will be shared with your college administrators for pilot evaluation.
4. After clicking **Create Student Account**, you are automatically signed in and redirected to the **Onboarding Wizard** (`/onboarding`).
5. Select your target track from the **4 Active Pilot Domains**:
   - **Python Developer** (Domain ID: 2) — Core algorithmic data structures, functional patterns, object-oriented systems, and asynchronous I/O.
   - **Java Developer** (Domain ID: 1) — Strong static typing, JVM memory architecture, OOP design patterns, exceptions, streams, and collection frameworks.
   - **Full Stack Web Developer** (Domain ID: 3) — Semantic HTML5, CSS Grid/Flexbox, JavaScript runtime event loops, RESTful Node.js APIs, and database persistence.
   - **Data Analyst** (Domain ID: 4) — Relational SQL aggregations, window functions, statistical data cleaning, Power BI DAX metrics, and automated dashboards.
   > *Note: The Forward Deployed Engineer (FDE) track is currently in faculty authoring and blocked for student enrollment during this pilot.*

---

## 3. Daily Learning Workflow (Days 1–14)

Every single day is structured into three continuous pedagogical phases:

```
┌─────────────────────────────────┐
│  Phase 1: Theory & Concepts     │ -> Deep dive, key terms, common misconceptions, visualizer
└────────────────┬────────────────┘
                 │
┌────────────────▼────────────────┐
│  Phase 2: Quick Checks & Drills │ -> Interactive self-assessment checks & concept mastery
└────────────────┬────────────────┘
                 │
┌────────────────▼────────────────┐
│  Phase 3: Real Coding Task      │ -> Sandboxed execution, auto-grader feedback, progressive hints
└────────────────┬────────────────┘
                 │
┌────────────────▼────────────────┐
│  Phase 4: Daily Pilot Feedback  │ -> 9-dimension ratings to improve your learning experience
└─────────────────────────────────┘
```

### 3.1. Concepts & Visualizers
- Read through the day's core concept blocks (`theory_deep_dive`, `example`, `common_mistakes`, and `key_terms`).
- Interact with the visualizer widget (e.g., Variable Scope Visualizer, Memory Model, Event Loop Simulator) to develop intuitive mental models.

### 3.2. Practical Task & Code Sandbox
- Open the daily task workspace.
- The starter code provides a non-leaking scaffold with clear `// TODO` or `# TODO` markers.
- **Run vs. Grade:**
  - **Run Code (`Ctrl+Enter` or "Run Code"):** Executes your code in the isolated sandbox without grading, letting you inspect stdout and print statements freely.
  - **Submit for Grading ("Grade & Submit"):** Evaluates your output against verified test criteria. A score $\ge 80\%$ is required to pass.

---

## 4. Progressive Hints System

OpportunityAI uses a **3-tier pedagogical hint ladder** to help you develop problem-solving independence:

> **Prerequisite:** You must write an initial attempt of at least **30 characters** in the code editor before unlocking hints. This ensures genuine effort before seeking assistance.

1. **Hint 1 — Conceptual Clue:** Explains the underlying computer science principle without revealing code.
2. **Hint 2 — Implementation Strategy:** Outlines step-by-step algorithms, data structures, or edge cases to consider.
3. **Hint 3 — Syntax / Code Clue:** Provides specific API calls, methods, or code patterns to complete the solution.

> *Hints must be unlocked sequentially (Level 1 $\rightarrow$ Level 2 $\rightarrow$ Level 3). You cannot skip levels.*

---

## 5. Reference Solution Unlocking

To safeguard academic integrity and deep learning:
- **Reference solutions are strictly hidden** while you are attempting the task.
- Once you submit your attempt (either passing or submitting your final effort), the **Reference Solution** and expert code walkthrough unlock automatically for you to compare implementations.

---

## 6. Daily 9-Dimension Pilot Feedback

At the end of each day, submit your daily reflection and rate the experience across 9 dimensions:
1. **Lesson Clarity** (1–5) — How clearly the concepts were explained.
2. **Topic Difficulty** (1–5) — How challenging the subject matter was.
3. **Practical Usefulness** (1–5) — Relevance to real industry engineering work.
4. **Task Difficulty** (1–5) — Difficulty of the coding challenge.
5. **Hints Quality** (1–5) — Did the progressive hints guide you without giving away the answer?
6. **Evaluation Feedback Quality** (1–5) — Clarity of auto-grader error messages and diffs.
7. **Concept Confidence** (1–5) — Your confidence in applying the concept independently.
8. **Technical Problems** (Text) — Any sandbox timeouts, UI rendering, or environment issues.
9. **Suggestions** (Text) — What would make tomorrow's lessons even better?

---

## 7. Troubleshooting & Support

### 7.1. Common Runtime Issues
- **Sandbox Execution Timeout:** Sandboxed code execution has a strict 10-second timeout. Ensure your algorithms have proper termination conditions and do not create infinite loops or recursion.
- **Syntax & Indentation Errors:** Python tasks require consistent 4-space indentation. Check terminal stdout/stderr for line numbers and traceback pointers.
- **Local Work Drafts:** Your editor code is continuously cached in browser local storage. If you accidentally refresh, your unsaved draft code is preserved.

### 7.2. Support Contact Channels
If you encounter technical issues or remain stuck on a concept for more than **30 minutes**, use the following support avenues:

1. **In-App Daily Feedback (Primary Verified Support Channel):**
   - In the **Daily Pilot Feedback** form at the bottom of each daily learning page, enter your issue under **Technical Problems**.
   - Submissions are logged immediately to the Lead Administrator's live pilot dashboard and technical issue triage queue. This is the fastest, directly verified support channel.
2. **College Pilot Coordinator:**
   - **Campus Contact:** `[PILOT COORDINATOR: Insert verified institutional email or campus contact here]`
   - **Helpdesk Hours:** 09:00 – 21:00 IST daily throughout the 14-day program.
3. **Campus Lab & Cohort Channel:**
   - Join your assigned college pilot communication group (Slack/Discord/WhatsApp) as directed by your campus lead instructor.
4. **Standard Support Request Format:**
   When reaching out, include:
   - Your registered student email
   - Target Track & Day Number (e.g., Python Developer, Day 1)
   - Task ID & Question Title
   - Error snippet or screenshot of auto-grader output
