# OpportunityAI — 14-Day Pilot Local Rehearsal Checklist

**Target Scope:** Controlled Local Rehearsal of the 14-Day Student Pilot Mode  
**Database Target:** Isolated Acceptance Clone (`scratch/acceptance_test_clone.db`)  
**Live Production Database:** `backend/opportunity.db` (STRICTLY PROTECTED & READ-ONLY)  
**Host Execution Policy:** `ALLOW_UNSAFE_HOST_EXECUTION = False` (Host execution prohibited; fails closed)

---

## Pre-Flight Environment Sanity

Before starting the pilot servers, verify the host state:

- [ ] Open PowerShell in the project root: `D:\Opportunity`.
- [ ] Confirm no stale processes occupy ports 8000 or 3000:
  ```powershell
  .\stop_pilot_mode.ps1
  ```
- [ ] Confirm test clone database exists and passes SQLite integrity check:
  ```powershell
  & backend\.venv\Scripts\python.exe -c "import sqlite3; c=sqlite3.connect('scratch/acceptance_test_clone.db'); print('Clone Integrity:', c.cursor().execute('PRAGMA integrity_check').fetchone()[0]); c.close()"
  ```
  *Expected Output:* `Clone Integrity: ok`
- [ ] Confirm live database is untouched:
  ```powershell
  & backend\.venv\Scripts\python.exe -c "import sqlite3; c=sqlite3.connect('backend/opportunity.db'); print('Live DB Users:', c.cursor().execute('SELECT count(1) FROM users').fetchone()[0]); c.close()"
  ```
  *Expected Output:* `Live DB Users: 113`

---

## Step 1: Launch Local Pilot Mode

- [ ] Execute the safe launcher script:
  ```powershell
  .\start_pilot_mode.ps1
  ```
- [ ] Verify console output displays the safety banner:
  - `[DATABASE] D:\Opportunity\scratch\acceptance_test_clone.db [ACTIVE]`
  - `[SAFETY] Live DB is UNTOUCHED`
  - `[SANDBOX] Safe Fail-Closed Policy Active (Host Exec: OFF)`
  - Backend PID and Frontend PID logged to `scratch/pilot_pids.json`.
- [ ] Verify Backend API health:
  - Open browser: `http://127.0.0.1:8000/docs`
  - Confirm Swagger API documentation loads with FastAPI endpoints.
- [ ] Verify Frontend health:
  - Open browser: `http://127.0.0.1:3000`
  - Confirm OpportunityAI landing page renders cleanly without JavaScript console errors.

---

## Step 2: Student Registration & Consent Gate

- [ ] In browser, navigate to: `http://127.0.0.1:3000/signup`.
- [ ] **Negative Test 1 — Missing Invite Code:**
  - Enter student name, email, password.
  - Leave **College Invite Code** blank.
  - Check consent box and submit.
  - *Verify:* Registration fails with explicit validation error requiring a college invite code.
- [ ] **Negative Test 2 — Missing Research Consent:**
  - Enter student name, email, password, and invite code `CAMPUS-2026`.
  - Uncheck **Academic Data Sharing Consent**.
  - Submit registration.
  - *Verify:* Form submission is blocked; mandatory consent is enforced.
- [ ] **Positive Test — Valid Registration:**
  - Full Name: `Pilot Student Demo`
  - Email: `pilot_demo_student@example.com`
  - Password: `StudentPass123!`
  - College Invite Code: `CAMPUS-2026`
  - Academic Data Sharing Consent: **Checked**
  - Click **Create Student Account**.
  - *Verify:* Account is created, JWT is issued, and browser redirects to `/onboarding`.

---

## Step 3: Student Onboarding & Track Selection

- [ ] In the **Onboarding Wizard** (`/onboarding`):
  - Course: `Computer Science & Engineering`
  - Year of Study: `3rd Year`
  - Hours per Week: `15`
  - Duration: `6 months`
- [ ] Select one of the **4 Active Pilot Domains**:
  - Python Developer (Domain ID: 2)
  - Java Developer (Domain ID: 1)
  - Full Stack Web Developer (Domain ID: 3)
  - Data Analyst (Domain ID: 4)
- [ ] Complete onboarding and confirm redirect to the student **Dashboard** (`/dashboard`).
- [ ] Confirm Dashboard displays Day 1 curriculum module for the selected domain.

---

## Step 4: Curriculum Learning & Quick Checks

- [ ] Click **Start Day 1** to open the Day Runner: `/curriculum/day/1/1`.
- [ ] Verify pedagogical components render:
  - **Theory Deep Dive:** Structured concepts with key terms and misconceptions.
  - **Interactive Visualizer:** Embedded interactive widget renders without layout shifts.
  - **Quick Check Questions:** Multiple-choice comprehension questions render.
- [ ] Select answers for Quick Check questions:
  - Verify immediate feedback on correct/incorrect selections.
  - Verify progress updates upon completion.

---

## Step 5: Practical Coding Sandbox & Hint Ladder

- [ ] Scroll to the practical coding task interface on Day 1.
- [ ] **Scaffolding Verification:**
  - Verify starter code displays structured `# TODO` or `// TODO` markers.
  - Verify starter code does NOT leak the reference solution.
- [ ] **Progressive Hint Ladder Verification:**
  - Verify Hint button is locked initially if code length is under 30 characters.
  - Type at least 30 characters of meaningful code in the editor.
  - Click **Unlock Hint 1**.
  - *Verify:* Level 1 Conceptual Clue unlocks without revealing code.
- [ ] **Code Execution Verification:**
  - Click **Run Code** or press `Ctrl+Enter`.
  - *Expected Behavior by Language:*
    - **SQL (Data Analyst):** Query executes in-memory SQLite sandbox with tabular stdout output.
    - **Python / Java / JS:** Because Docker is not installed on this Windows machine, the sandbox safely fails closed and displays:
      `Secure [Language] execution requires containerized isolation (Docker)...`
      *(This verifies host safety policy `ALLOW_UNSAFE_HOST_EXECUTION=False` is active).*

---

## Step 6: Daily 9-Dimension Pilot Feedback

- [ ] Scroll to the bottom of the daily learning page to locate the **Daily Pilot Feedback** form.
- [ ] Complete all 7 numerical rating sliders (1 to 5):
  1. Lesson Clarity
  2. Topic Difficulty
  3. Practical Usefulness
  4. Task Difficulty
  5. Hints Quality
  6. Evaluation Feedback Quality
  7. Concept Confidence
- [ ] In the **Technical Problems** text area, input a test message:
  `"Rehearsal test: Sandbox execution returned environment_unavailable as expected on host without Docker."`
- [ ] In the **Suggestions** text area, input:
  `"Rehearsal test: UI and concept layout verified cleanly."`
- [ ] Click **Submit Daily Feedback**.
- [ ] Verify confirmation toast/banner: *"Feedback submitted successfully"*.

---

## Step 7: Head Admin Pilot Dashboard Verification

- [ ] In an incognito tab or separate browser window, open: `http://127.0.0.1:3000/login`.
- [ ] Log in with Head Admin credentials:
  - Email: `admin@opportunity.ai`
  - Password: `[CONFIGURED_ADMIN_PASSWORD]`
- [ ] Navigate to `/admin/pilot`.
- [ ] **Cohort Overview Verification:**
  - Verify total enrolled students count updates to include the registered rehearsal student.
- [ ] **College Selector Filtering:**
  - Select the college associated with `CAMPUS-2026` from the dropdown selector.
  - *Verify:* Metrics, student list, and task completion rates re-scope strictly to the selected college.
- [ ] **Technical Issue Triage Queue:**
  - Check the pilot feedback and technical issue table at the bottom of `/admin/pilot`.
  - *Verify:* The test student's technical issue feedback appears in the queue with timestamp and comment.

---

## Step 8: Clean Shutdown & Verification

- [ ] Return to the main PowerShell terminal.
- [ ] Execute the safe stopper script:
  ```powershell
  .\stop_pilot_mode.ps1
  ```
- [ ] Verify console output:
  - `[STOPPED] Terminated OpportunityAI Backend process (PID ...)`
  - `[STOPPED] Terminated OpportunityAI Frontend process (PID ...)`
  - `[INFO] Port 8000 is free.`
  - `[INFO] Port 3000 is free.`
  - `OpportunityAI pilot mode shutdown complete.`
- [ ] Verify live database remains completely untouched:
  ```powershell
  & backend\.venv\Scripts\python.exe -c "import sqlite3; c=sqlite3.connect('backend/opportunity.db'); print('Live DB Integrity:', c.cursor().execute('PRAGMA integrity_check').fetchone()[0]); print('Live DB Users:', c.cursor().execute('SELECT count(1) FROM users').fetchone()[0]); c.close()"
  ```
  *Expected Output:* `Live DB Integrity: ok`, `Live DB Users: 113`.
