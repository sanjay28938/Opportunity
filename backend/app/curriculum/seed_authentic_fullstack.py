"""Seeder for the authentic 26-Week / 182-Day Full-Stack Web Developer Study Plan into OpportunityAI database.
"""

import json
import logging
import os
from sqlalchemy import select
from sqlalchemy.orm import Session
from app.database import SessionLocal
from app.models.curriculum import (
    CurriculumWeek,
    CurriculumDay,
    Concept,
    QuickCheckQuestion,
    DayTask,
    TaskHint,
)

logger = logging.getLogger("opportunity.curriculum.authentic_seeder")
logging.basicConfig(level=logging.INFO)

JSON_PATH = os.path.join(os.path.dirname(__file__), "parsed_26w_fullstack.json")


def generate_code_example_for_topic(week_num: int, day_num: int, topic_title: str, day_title: str) -> dict[str, str]:
    """Generates an authentic, working code example tailored to the specific week's tech stack."""
    t_low = (topic_title + " " + day_title).lower()
    
    # HTML / Web Basics (Week 1)
    if week_num == 1:
        if "http" in t_low or "dns" in t_low or "client" in t_low or "server" in t_low:
            return {
                "code": "<!-- Web Architecture: Client/Server Request Flow -->\n<!DOCTYPE html>\n<html lang=\"en\">\n<head>\n  <meta charset=\"UTF-8\" />\n  <title>Opportunity Engine</title>\n</head>\n<body>\n  <header>\n    <h1>Full Stack Web Architecture</h1>\n    <p>HTTP Status: <span id=\"status\">200 OK</span></p>\n  </header>\n</body>\n</html>",
                "output": "HTTP Status: 200 OK"
            }
        elif "form" in t_low or "table" in t_low or "list" in t_low:
            return {
                "code": "<!-- Semantic Registration Form -->\n<form action=\"/api/register\" method=\"POST\">\n  <label for=\"username\">Developer Name:</label>\n  <input type=\"text\" id=\"username\" name=\"username\" required />\n  \n  <label for=\"stack\">Primary Track:</label>\n  <select id=\"stack\" name=\"stack\">\n    <option value=\"fullstack\">Full Stack Web</option>\n    <option value=\"python\">Python AI / Backend</option>\n  </select>\n  \n  <button type=\"submit\">Enroll Today</button>\n</form>",
                "output": "Form validated & submitted"
            }
        else:
            return {
                "code": "<!-- Semantic Document Hierarchy -->\n<main>\n  <article aria-labelledby=\"title\">\n    <h1 id=\"title\">Modern Web Development</h1>\n    <section>\n      <h2>Core Architecture</h2>\n      <p>Semantic HTML powers accessibility and browser rendering engines.</p>\n    </section>\n  </article>\n</main>",
                "output": "Semantic tree rendered successfully"
            }

    # CSS (Week 2)
    elif week_num == 2:
        if "flexbox" in t_low:
            return {
                "code": "/* Modern CSS Flexbox Navigation */\n.navbar {\n  display: flex;\n  justify-content: space-between;\n  align-items: center;\n  padding: 1rem 2rem;\n  background: #0f172a;\n  color: #f8fafc;\n}\n\n.nav-links {\n  display: flex;\n  gap: 1.5rem;\n  list-style: none;\n}",
                "output": "Flexbox axis aligned: justify-content space-between"
            }
        elif "grid" in t_low:
            return {
                "code": "/* Responsive CSS Grid Dashboard */\n.dashboard-grid {\n  display: grid;\n  grid-template-columns: repeat(auto-fit, minmax(280px, 1fr));\n  gap: 1.5rem;\n  padding: 2rem;\n}",
                "output": "CSS Grid layout rendered: repeat(auto-fit, minmax(280px, 1fr))"
            }
        else:
            return {
                "code": "/* CSS 3D Box Model & Border-Box Sizing */\n* {\n  box-sizing: border-box;\n  margin: 0;\n  padding: 0;\n}\n\n.card {\n  margin: 1.5rem;\n  padding: 1.25rem;\n  border: 2px solid #6366f1;\n  border-radius: 0.75rem;\n  background: #1e293b;\n}",
                "output": "Box model computed: total width = content + padding + border"
            }

    # JavaScript Core (Weeks 3 - 5)
    elif week_num in [3, 4, 5]:
        if "loop" in t_low or "iteration" in t_low:
            return {
                "code": "// JavaScript Loop Accumulator Pattern\nconst metrics = [12, 28, 45, 60, 85];\nlet runningTotal = 0;\n\nfor (let i = 0; i < metrics.length; i++) {\n  runningTotal += metrics[i];\n  console.log(`Step ${i + 1}: index=${i}, current=${metrics[i]}, total=${runningTotal}`);\n}\n\nconsole.log('Final Accumulated Metric:', runningTotal);",
                "output": "Final Accumulated Metric: 230"
            }
        elif "async" in t_low or "promise" in t_low or "fetch" in t_low or "event loop" in t_low:
            return {
                "code": "// Asynchronous Event Loop & Promise Microtask\nasync function fetchCurriculumMilestone(dayId) {\n  console.log('[1] Initiating fetch for day:', dayId);\n  \n  const promise = new Promise((resolve) => {\n    setTimeout(() => resolve({ dayId, status: 'Unlocked' }), 50);\n  });\n  \n  const result = await promise;\n  console.log('[2] Microtask resolved:', result);\n  return result;\n}\n\nfetchCurriculumMilestone(15);",
                "output": "[1] Initiating fetch for day: 15\n[2] Microtask resolved: { dayId: 15, status: 'Unlocked' }"
            }
        elif "dom" in t_low or "event" in t_low:
            return {
                "code": "// DOM Event Delegation & Dynamic Node Tree Mutation\ndocument.querySelector('#todo-list').addEventListener('click', (event) => {\n  if (event.target.matches('button.delete-btn')) {\n    const item = event.target.closest('li');\n    console.log('Removing item:', item.dataset.id);\n    item.remove();\n  }\n});",
                "output": "Event bubbling handled at parent delegation node"
            }
        else:
            return {
                "code": "// JavaScript Dynamic Memory & Primitive vs Reference\nlet userRole = 'FullStackStudent'; // Primitive: stored by value\nlet profile = { name: 'Nancy', week: 3 }; // Reference: stored in heap\n\nconst clonedProfile = { ...profile, completedDays: 15 };\nconsole.log('Profile Heap Reference:', clonedProfile);",
                "output": "Profile Heap Reference: { name: 'Nancy', week: 3, completedDays: 15 }"
            }

    # React (Weeks 6 - 8)
    elif week_num in [6, 7, 8]:
        return {
            "code": "// React Component Architecture & Reactive State Hook\nimport React, { useState, useEffect } from 'react';\n\nexport function DayTracker({ dayNumber, dayTitle }) {\n  const [isCompleted, setIsCompleted] = useState(false);\n\n  const handleToggle = () => {\n    setIsCompleted((prev) => !prev);\n    console.log(`Day ${dayNumber} state updated to:`, !isCompleted);\n  };\n\n  return (\n    <div className=\"p-4 rounded-xl border border-slate-800 bg-slate-900\">\n      <h3 className=\"text-lg font-bold text-white\">Day {dayNumber}: {dayTitle}</h3>\n      <button onClick={handleToggle} className=\"mt-2 px-3 py-1.5 rounded bg-indigo-600 text-white font-medium\">\n        {isCompleted ? 'Mark Pending' : 'Mark Completed'}\n      </button>\n    </div>\n  );\n}",
            "output": "React Component rendered with reactive local state hook"
        }

    # Node.js & Express (Week 9)
    elif week_num == 9:
        return {
            "code": "// Express.js Modular REST Router & Middleware Pipeline\nimport express from 'express';\n\nconst router = express.Router();\n\n// Request Logging Middleware\nrouter.use((req, res, next) => {\n  console.log(`[HTTP] ${req.method} ${req.path} - Timestamp: ${Date.now()}`);\n  next();\n});\n\nrouter.get('/api/curriculum/week/:id', (req, res) => {\n  const weekId = parseInt(req.params.id, 10);\n  res.json({ week: weekId, status: 'Active', topicsCount: 7 });\n});\n\nexport default router;",
            "output": "[HTTP] GET /api/curriculum/week/9 - Status 200 OK"
        }

    # SQL & Databases (Weeks 10 - 11)
    elif week_num in [10, 11]:
        return {
            "code": "-- PostgreSQL Relational Schema & Relational INNER JOIN\nSELECT \n  c.id AS customer_id,\n  c.full_name,\n  COUNT(o.id) AS total_orders,\n  COALESCE(SUM(o.total_amount), 0.00) AS total_spent\nFROM customers c\nLEFT JOIN orders o ON c.id = o.customer_id\nWHERE c.is_active = TRUE\nGROUP BY c.id, c.full_name\nORDER BY total_spent DESC\nLIMIT 10;",
            "output": "Query executed: 10 rows returned in 4ms"
        }

    # Backend Architecture, Config & Layered Services (Week 12)
    elif week_num == 12:
        return {
            "code": "// Layered Architecture & Environment Configuration\nimport { z } from 'zod';\n\nconst EnvironmentSchema = z.object({\n  PORT: z.coerce.number().default(4000),\n  NODE_ENV: z.enum(['development', 'production', 'test']).default('production'),\n  DATABASE_URL: z.string().min(1),\n  JWT_SECRET: z.string().min(16),\n});\n\nexport const env = EnvironmentSchema.parse({\n  PORT: process.env.PORT || 4000,\n  NODE_ENV: process.env.NODE_ENV || 'production',\n  DATABASE_URL: process.env.DATABASE_URL || 'postgresql://app:secret@localhost:5432/app_db',\n  JWT_SECRET: process.env.JWT_SECRET || 'super_secure_production_secret_key_123',\n});\n\nexport class UserService {\n  async findById(userId: string) {\n    console.log(`[Service] Finding user ${userId} using verified config`);\n    return { id: userId, verified: true };\n  }\n}",
            "output": "Service module initialized with validated environment schema"
        }

    # TypeScript (Week 14)
    elif week_num == 14:
        return {
            "code": "// TypeScript Interfaces, Generics & Strict Type Guards\ninterface CurriculumMilestone {\n  dayNumber: number;\n  title: string;\n  visualizer: 'http_request_response' | 'dom_tree' | 'css_box_model' | 'code_trace';\n  isCheckpoint: boolean;\n}\n\nfunction validateMilestone<T extends CurriculumMilestone>(milestone: T): boolean {\n  console.log(`Validating Day ${milestone.dayNumber}: ${milestone.title}`);\n  return milestone.dayNumber > 0 && milestone.dayNumber <= 182;\n}\n\nvalidateMilestone({ dayNumber: 95, title: 'TypeScript Generics', visualizer: 'code_trace', isCheckpoint: false });",
            "output": "TypeScript compilation passed: 0 type errors"
        }

    # Default Full Stack Example
    return {
        "code": f"// Full Stack Engineering: {day_title}\n// Topic: {topic_title}\nexport async function executeConceptDrill() {{\n  console.log('Executing drill for: {topic_title}');\n  const result = {{ status: 'Verified', timestamp: new Date().toISOString() }};\n  return result;\n}}\nexecuteConceptDrill();",
        "output": f"Executing drill for: {topic_title}\nStatus: Verified"
    }


def seed_authentic_curriculum_domain3(db: Session) -> dict[str, int]:
    """Populates Domain 3 with the exact 26-week / 182-day syllabus parsed from the user prompt."""
    with open(JSON_PATH, "r", encoding="utf-8") as f:
        weeks_data = json.load(f)

    domain_id = 3
    logger.info(f"Loaded {len(weeks_data)} weeks from {JSON_PATH}. Seeding into Domain {domain_id}...")

    # Fetch existing weeks for domain 3
    existing_weeks = {
        w.week_number: w
        for w in db.execute(
            select(CurriculumWeek).where(CurriculumWeek.domain_id == domain_id)
        ).scalars().all()
    }

    counts = {"weeks": 0, "days": 0, "concepts": 0, "tasks": 0, "questions": 0}

    for w_data in weeks_data:
        w_num = w_data["week_number"]
        w_title = w_data["title"]
        w_goal = f"{w_data['goal']}. Deliverable: {w_data['deliverable']}" if w_data.get("deliverable") else w_data["goal"]

        week_obj = existing_weeks.get(w_num)
        if not week_obj:
            week_obj = CurriculumWeek(
                domain_id=domain_id,
                week_number=w_num,
                title=w_title,
                goal=w_goal,
                status="published",
                reviewer_note="Authentic 26-Week Study Plan (November 2026)",
            )
            db.add(week_obj)
            db.flush()
            counts["weeks"] += 1
            existing_weeks[w_num] = week_obj
        else:
            week_obj.title = w_title
            week_obj.goal = w_goal
            week_obj.reviewer_note = "Authentic 26-Week Study Plan (November 2026)"
            db.flush()

        # Existing days for this week
        existing_days = {
            d.day_number: d
            for d in db.execute(
                select(CurriculumDay).where(CurriculumDay.week_id == week_obj.id)
            ).scalars().all()
        }

        for d_data in w_data.get("days", []):
            d_num = d_data["day_number"]
            d_in_week = d_data["day_in_week"]
            d_title = d_data["title"]
            d_study = d_data.get("study", "")
            d_practice = d_data.get("practice", "")
            d_prepare = d_data.get("prepare", "")
            d_everyday = d_data.get("everyday_analogy", "")
            d_problem = d_data.get("problem", "")
            d_live_demo = d_data.get("live_demo", "")
            d_vis = d_data.get("visualizer", "code_trace")

            prepare_items = [d_prepare] if d_prepare else [
                "Verify local runtime environment",
                "Review yesterday's code and mistake log"
            ]

            recap_q = [
                {
                    "question": f"What is the key takeaway from Day {d_num}: {d_title}?",
                    "answer": d_study[:180] if d_study else f"Master practical implementations of {d_title}."
                }
            ]

            day_obj = existing_days.get(d_in_week)
            if not day_obj:
                day_obj = CurriculumDay(
                    week_id=week_obj.id,
                    day_number=d_in_week,
                    title=f"Day {d_num}: {d_title}",
                    goal=f"Study: {d_study[:200]}" if d_study else f"Master {d_title}.",
                    estimated_minutes=180 if d_in_week == 6 else 150,
                    prepare_items=prepare_items,
                    recap_questions=recap_q,
                )
                db.add(day_obj)
                db.flush()
                counts["days"] += 1
                existing_days[d_in_week] = day_obj
            else:
                day_obj.title = f"Day {d_num}: {d_title}"
                day_obj.goal = f"Study: {d_study[:200]}" if d_study else f"Master {d_title}."
                day_obj.prepare_items = prepare_items
                day_obj.recap_questions = recap_q
                db.flush()

            # Existing concepts for this day
            existing_concepts = {
                c.order_index: c
                for c in db.execute(
                    select(Concept).where(Concept.day_id == day_obj.id)
                ).scalars().all()
            }

            topics = d_data.get("topics", [])
            for t_idx, topic in enumerate(topics, 1):
                t_title = topic["title"]
                concept_id = f"d3_w{w_num}d{d_in_week}_c{t_idx}"

                # Synthesize unique, concept-specific depth (definition, mechanics, analogy, problem, code, visualizer)
                from app.curriculum.concept_knowledge import synthesize_concept_content
                concept_data = synthesize_concept_content(
                    topic_title=t_title,
                    day_title=d_title,
                    week_num=w_num,
                    day_num=d_num,
                    order_idx=t_idx,
                    day_study=d_study,
                    day_practice=d_practice,
                    day_everyday=d_everyday,
                    day_problem=d_problem,
                    day_live_demo=d_live_demo,
                    visualizer=d_vis,
                )

                content_blocks = [
                    {
                        "type": "theory_deep_dive",
                        "title": f"Technical Deep-Dive: {concept_data['title']}",
                        "paragraphs": concept_data.get("paragraphs", [concept_data["definition"]]),
                        "formal_foundations": concept_data.get("formal_foundations", []),
                        "analogy": concept_data["analogy"],
                        "mechanics_explanation": concept_data.get("mechanics_explanation", ""),
                        "mechanics": concept_data.get("mechanics", []),
                        "problem_solved": concept_data["problem_solved"],
                        "code_anatomy": concept_data.get("code_anatomy", []),
                        "failure_modes": concept_data.get("failure_modes", []),
                        "tradeoffs_matrix": concept_data.get("tradeoffs_matrix", {}),
                        "interview_qa": concept_data.get("interview_qa", []),
                    },
                    {
                        "type": "points",
                        "items": [
                            {
                                "text": f"Technical Overview: {concept_data['title']}",
                                "paragraphs": concept_data.get("paragraphs", [concept_data["definition"]]),
                                "subpoints": [
                                    concept_data["definition"],
                                    f"Intuitive Analogy: {concept_data['analogy']}",
                                    f"Production Application: {concept_data['problem_solved']}",
                                ] + concept_data.get("mechanics", []),
                            }
                        ],
                    },
                    {
                        "type": "takeaway",
                        "title": f"Key Takeaway & Mental Model: {concept_data['title']}",
                        "content": concept_data["takeaway"],
                    },
                    {
                        "type": "example",
                        "title": f"Working Example: {concept_data['title']}",
                        "explanation": f"Hands-on syntax illustrating {concept_data['title']} in production workflows:",
                        "code": concept_data["example_code"],
                        "output": concept_data["example_output"],
                    },
                    {
                        "type": "visual",
                        "visualizer": concept_data["visualizer"],
                        "params": {
                            "lessonLabel": f"Week {w_num} · Day {d_num} · {concept_data['title']}",
                            "language": "html" if w_num == 1 else ("css" if w_num == 2 else ("javascript" if w_num in [3, 4, 5, 6, 7, 8, 9] else ("sql" if w_num in [10, 11] else "typescript"))),
                            "code": concept_data["example_code"],
                            "conceptId": concept_id,
                        },
                        "steps": [
                            {"caption": f"Step 1: Initialize runtime context for {concept_data['title']}"},
                            {"caption": f"Step 2: Execute core mechanics and verify invariants for {concept_data['title']}"},
                            {"caption": f"Step 3: Output result and complete milestone for {concept_data['title']}"},
                        ],
                        "alt_text": f"Interactive visualization model for {concept_data['title']}",
                    },
                    {
                        "type": "program",
                        "title": f"Practice Task: {concept_data['title']}",
                        "goal": concept_data.get("problem_statement") or f"Implement and verify {concept_data['title']}.",
                        "code": concept_data["starter_code"],
                        "expected_output": concept_data["expected_output"],
                        "steps": [
                            {"line": 1, "explanation": "Inspect starter scaffold and initialize local variables."},
                            {"line": 2, "explanation": "Execute implementation logic and verify outputs."},
                        ],
                    },
                ]

                c_obj = existing_concepts.get(t_idx)
                if not c_obj:
                    c_obj = Concept(
                        id=concept_id,
                        day_id=day_obj.id,
                        order_index=t_idx,
                        title=concept_data["title"],
                        estimated_minutes=30,
                        is_core=True,
                        difficulty="basic" if w_num <= 4 else ("intermediate" if w_num <= 16 else "advanced"),
                        prerequisites=[],
                        content_blocks=content_blocks,
                    )
                    db.add(c_obj)
                    db.flush()
                    counts["concepts"] += 1
                    existing_concepts[t_idx] = c_obj
                else:
                    c_obj.title = concept_data["title"]
                    c_obj.content_blocks = content_blocks
                    db.flush()

                # Add / update quick check questions
                existing_q = db.execute(
                    select(QuickCheckQuestion).where(QuickCheckQuestion.concept_id == c_obj.id)
                ).scalars().all()

                qc1_data = concept_data.get("qc1", {})
                q1_text = qc1_data.get("q", f"In {concept_data['title']}, what is the fundamental purpose?")
                q1_opts = qc1_data.get("opts", [
                    concept_data.get("definition", "")[:150],
                    "It forces synchronous WebAssembly execution on every microtask tick.",
                    "It converts standard HTTP requests to unencrypted raw UDP datagrams.",
                    "It prevents garbage collection from freeing memory in client sessions.",
                ])
                q1_ans = qc1_data.get("ans", 0)
                q1_exp = qc1_data.get("exp", f"{concept_data['title']} enforces core invariants and predictable execution.")

                qc2_data = concept_data.get("qc2", {})
                q2_text = qc2_data.get("q", f"What real-world problem does {concept_data['title']} directly address?")
                q2_opts = qc2_data.get("opts", [
                    concept_data.get("problem_solved", "")[:150],
                    "Hardware clock drift across virtualized hypervisors.",
                    "Complete physical disconnection of transatlantic network cables.",
                    "Automatic deletion of system files in the operating system root directory.",
                ])
                q2_ans = qc2_data.get("ans", 0)
                q2_exp = qc2_data.get("exp", f"Practical implementation directly solves: {concept_data.get('problem_solved', '')[:120]}.")

                if not existing_q:
                    q1 = QuickCheckQuestion(
                        concept_id=c_obj.id,
                        order_index=1,
                        question=q1_text,
                        options=q1_opts,
                        correct_option_index=q1_ans,
                        explanation=q1_exp,
                    )
                    q2 = QuickCheckQuestion(
                        concept_id=c_obj.id,
                        order_index=2,
                        question=q2_text,
                        options=q2_opts,
                        correct_option_index=q2_ans,
                        explanation=q2_exp,
                    )
                    db.add(q1)
                    db.add(q2)
                    counts["questions"] += 2
                else:
                    if len(existing_q) >= 1:
                        existing_q[0].question = q1_text
                        existing_q[0].options = q1_opts
                        existing_q[0].correct_option_index = q1_ans
                        existing_q[0].explanation = q1_exp
                    if len(existing_q) >= 2:
                        existing_q[1].question = q2_text
                        existing_q[1].options = q2_opts
                        existing_q[1].correct_option_index = q2_ans
                        existing_q[1].explanation = q2_exp
                    db.flush()

            # Check / add DayTask
            existing_task = db.execute(
                select(DayTask).where(DayTask.day_id == day_obj.id)
            ).scalars().first()

            task_instructions = f"### Daily Hands-On Practice\n\n{d_practice}\n\n**Everyday Analogy**: {d_everyday}\n\n**Real Problem**: {d_problem}"
            
            task_lang = "html" if w_num == 1 else ("css" if w_num == 2 else ("sql" if w_num in [11, 12] else "javascript"))
            if task_lang == "html":
                task_starter = f"<!-- Day {d_num} Hands-On Challenge: {d_title} -->\n<!-- Practice: {d_practice} -->\n<div id=\"challenge\">\n  <h2>{d_title}</h2>\n  <p>Implement structured content here.</p>\n</div>"
                task_expected = f'<div id="challenge">\n  <h2>{d_title}</h2>\n  <p>Implement structured content here.</p>\n</div>'
            elif task_lang == "css":
                task_starter = f"/* Day {d_num} Hands-On Challenge: {d_title} */\n/* Practice: {d_practice} */\n.challenge-card {{\n  display: flex;\n  padding: 1.5rem;\n  border-radius: 0.5rem;\n}}"
                task_expected = f".challenge-card {{\n  display: flex;\n  padding: 1.5rem;\n  border-radius: 0.5rem;\n}}"
            elif task_lang == "sql":
                task_starter = f"-- Day {d_num} Hands-On Challenge: {d_title}\n-- Practice: {d_practice}\nSELECT * FROM daily_records WHERE status = 'completed';"
                task_expected = "SELECT * FROM daily_records WHERE status = 'completed';"
            else:
                task_starter = f"// Day {d_num} Hands-On Challenge: {d_title}\n// Practice: {d_practice}\nexport function solveChallenge() {{\n  return 'Challenge Completed: {d_title}';\n}}\nconsole.log(solveChallenge());"
                task_expected = f"Challenge Completed: {d_title}"

            if not existing_task:
                task_obj = DayTask(
                    day_id=day_obj.id,
                    task_key=f"task_w{w_num}d{d_in_week}",
                    task_type="mini_build" if d_in_week == 6 else "write_code",
                    title=f"Day {d_num} Drill: {d_title}",
                    statement=task_instructions,
                    requires_concepts=[topic["title"] for topic in topics],
                    verification_criteria=f"Verify complete execution of {d_title} practice requirements.",
                    reference_solution=task_starter,
                    starter_code=task_starter,
                    expected_output=task_expected,
                    order_index=1,
                )
                db.add(task_obj)
                db.flush()
                counts["tasks"] += 1
            else:
                existing_task.title = f"Day {d_num} Drill: {d_title}"
                existing_task.statement = task_instructions
                existing_task.starter_code = task_starter
                existing_task.expected_output = task_expected
                db.flush()

    db.commit()
    logger.info(f"Seeding completed successfully! Counts: {counts}")
    return counts


if __name__ == "__main__":
    db = SessionLocal()
    try:
        seed_authentic_curriculum_domain3(db)
    finally:
        db.close()
