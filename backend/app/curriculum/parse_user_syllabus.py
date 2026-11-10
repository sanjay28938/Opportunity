import re
import json

def parse_full_syllabus(file_path: str):
    with open(file_path, "r", encoding="utf-8") as f:
        text = f.read()

    # Find where the syllabus starts and where notes/visualizer refinement start
    start_pos = text.find("Week 1: Web Basics and HTML")
    end_pos = text.find("Notes for reviewers")
    if start_pos == -1 or end_pos == -1:
        raise ValueError(f"Could not find syllabus bounds: start={start_pos}, end={end_pos}")

    syllabus_text = text[start_pos:end_pos]

    # Split into weeks
    week_blocks = re.split(r"\n(?=Week\s+\d+:)", syllabus_text)
    
    weeks = []
    total_days = 0

    # Model mapping dictionary based on live demos and concepts
    def get_visualizer_for_day(title: str, study: str, live_demo: str) -> str:
        t_low = (title + " " + study + " " + live_demo).lower()
        if "http request flow" in t_low or "dns" in t_low or ("http" in t_low and "client" in t_low):
            return "http_request_response"
        elif "dom" in t_low or "tree" in t_low or "html structure" in t_low:
            return "dom_tree"
        elif "box model" in t_low or "margin" in t_low or "padding" in t_low:
            return "css_box_model"
        elif "flexbox" in t_low or "grid" in t_low:
            return "css_box_model"
        elif "event loop" in t_low or "microtask" in t_low or "settimeout" in t_low or "async" in t_low:
            return "event_loop"
        elif "call stack" in t_low or "recursion" in t_low or "execution context" in t_low:
            return "execution_call_stack"
        elif "loop" in t_low or "while" in t_low or "for" in t_low:
            return "loop_execution_flow"
        elif "array" in t_low or "list" in t_low or "index" in t_low:
            return "array_memory_layout"
        elif "variable" in t_low or "primitive" in t_low or "reference" in t_low or "scope" in t_low:
            return "variable_reference_memory"
        elif "sql" in t_low or "join" in t_low or "database" in t_low or "postgres" in t_low:
            return "sql_joins"
        elif "branch" in t_low or "if" in t_low or "condition" in t_low:
            return "control_flow"
        elif "slice" in t_low or "string" in t_low:
            return "string_slicing"
        elif "hash" in t_low or "map" in t_low or "dictionary" in t_low:
            return "hashmap_buckets"
        elif "oop" in t_low or "class" in t_low or "object" in t_low or "inheritance" in t_low:
            return "oop_objects"
        elif "jvm" in t_low or "heap" in t_low:
            return "jvm_memory"
        elif "thread" in t_low or "concurrency" in t_low:
            return "thread_timeline"
        else:
            return "code_trace"

    for w_idx, wb in enumerate(week_blocks, 1):
        lines = [l.strip() for l in wb.splitlines() if l.strip()]
        if not lines:
            continue
        
        # Header: Week X: Title
        w_head = lines[0]
        w_title = w_head.split(":", 1)[1].strip() if ":" in w_head else w_head
        
        goal = ""
        deliverable = ""
        day_start_idx = 1
        
        if len(lines) > 1 and lines[1].startswith("Goal:"):
            g_line = lines[1]
            if "Deliverable:" in g_line:
                parts = g_line.split("Deliverable:", 1)
                goal = parts[0].replace("Goal:", "").strip().rstrip(".")
                deliverable = parts[1].strip()
            else:
                goal = g_line.replace("Goal:", "").strip()
            day_start_idx = 2

        # Split week into days
        day_text = "\n".join(lines[day_start_idx:])
        day_blocks = re.split(r"\n(?=Day\s+\d+:)", "\n" + day_text)

        days_list = []
        for db in day_blocks:
            d_lines = [l.strip() for l in db.splitlines() if l.strip()]
            if not d_lines:
                continue
            if not d_lines[0].startswith("Day "):
                continue

            d_head = d_lines[0]
            d_match = re.match(r"Day\s+(\d+):\s*(.*)", d_head)
            if not d_match:
                continue
            
            day_num = int(d_match.group(1))
            day_title = d_match.group(2).strip()
            day_in_week = ((day_num - 1) % 7) + 1

            study = ""
            practice = ""
            prepare = ""
            everyday = ""
            problem = ""
            live_demo = ""

            for l in d_lines[1:]:
                clean_line = l.lstrip("•").lstrip("-").lstrip("*").strip()
                if clean_line.startswith("Study:"):
                    study = clean_line.replace("Study:", "").strip()
                elif clean_line.startswith("Practice:"):
                    practice = clean_line.replace("Practice:", "").strip()
                elif clean_line.startswith("Prepare:"):
                    prepare = clean_line.replace("Prepare:", "").strip()
                elif clean_line.startswith("Real-world example:"):
                    rw = clean_line.replace("Real-world example:", "").strip()
                    if "Problem:" in rw:
                        p_parts = rw.split("Problem:", 1)
                        everyday = p_parts[0].replace("Everyday:", "").strip().rstrip(".")
                        problem = p_parts[1].strip()
                    else:
                        everyday = rw
                elif clean_line.startswith("Live demo:"):
                    live_demo = clean_line.replace("Live demo:", "").strip()

            vis = get_visualizer_for_day(day_title, study, live_demo)

            # Build sub-topics for this day
            topics = []
            if day_in_week == 6:
                topics = [
                    {
                        "title": f"Specification & Architecture: {day_title.replace('Mini-project: ', '')}",
                        "desc": study if study else "Project scoping, component hierarchy, and required schemas.",
                        "type": "Architecture"
                    },
                    {
                        "title": "Hands-On Implementation & Core Mechanics",
                        "desc": practice,
                        "type": "Implementation"
                    },
                    {
                        "title": "Testing, Deployment & Documentation",
                        "desc": prepare if prepare else "Verification criteria, README writeup, and live push.",
                        "type": "Deployment"
                    }
                ]
            elif day_in_week == 7:
                topics = [
                    {
                        "title": "Recap & Concept Consolidation",
                        "desc": study,
                        "type": "Consolidation"
                    },
                    {
                        "title": "Targeted Code Review & Refactoring",
                        "desc": practice,
                        "type": "Review"
                    },
                    {
                        "title": "Forward Look & Upcoming Stack Preparation",
                        "desc": prepare,
                        "type": "Preparation"
                    }
                ]
            else:
                raw_items = [s.strip() for s in re.split(r"[;,]\s*", study) if len(s.strip()) > 3]
                if len(raw_items) < 3:
                    raw_items = [
                        f"{day_title} Core Concepts",
                        f"{day_title} Architecture & Patterns",
                        f"{day_title} Practical Execution"
                    ]
                for idx, item in enumerate(raw_items[:4], 1):
                    topics.append({
                        "title": item[0].upper() + item[1:],
                        "desc": f"Technical breakdown, mental models, and production usage of {item}.",
                        "type": "Concept"
                    })

            is_checkpoint = day_num in [20, 40, 60, 80, 100, 120, 140, 160, 180]

            days_list.append({
                "day_number": day_num,
                "day_in_week": day_in_week,
                "title": day_title,
                "study": study,
                "practice": practice,
                "prepare": prepare,
                "everyday_analogy": everyday,
                "problem": problem,
                "live_demo": live_demo,
                "visualizer": vis,
                "is_checkpoint": is_checkpoint,
                "topics": topics
            })
            total_days += 1

        weeks.append({
            "week_number": w_idx,
            "title": w_title,
            "goal": goal,
            "deliverable": deliverable,
            "days": days_list
        })

    print(f"Parsed {len(weeks)} weeks and {total_days} days successfully.")
    return weeks

if __name__ == "__main__":
    weeks = parse_full_syllabus(r"C:\Users\sanju\.gemini\antigravity\brain\dba80155-88b1-4ac2-8989-a6bba5ae8cc8\scratch\user_syllabus_raw.txt")
    out_file = r"d:\Opportunity\backend\app\curriculum\parsed_26w_fullstack.json"
    with open(out_file, "w", encoding="utf-8") as f:
        json.dump(weeks, f, indent=2)
    print("Saved parsed curriculum JSON to", out_file)
