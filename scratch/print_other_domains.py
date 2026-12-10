import json

with open("scratch/task_audit_results.json") as f:
    data = json.load(f)

for dom in ["Python Developer", "Java Developer", "Full Stack Web Developer", "Data Analyst"]:
    tasks = [t for t in data if t["domain_name"] == dom]
    print(f"\n=== {dom} ({len(tasks)} tasks) ===")
    for t in tasks:
        print(f"Day {t['day_number']} (Task ID {t['id']}): '{t['title']}'")
        print(f"  Requires concepts: {t['requires_concepts']}")
        print(f"  Hints: {t['hints_count']} | Attempts: {t['attempts_count']}")
        print(f"  Issues ({len(t['issues'])}):")
        for iss in t["issues"]:
            print(f"    * {iss}")
