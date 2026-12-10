import json

with open("scratch/task_audit_results.json") as f:
    data = json.load(f)

for dom in ["Python Developer", "Java Developer", "Full Stack Web Developer"]:
    tasks = [t for t in data if t["domain_name"] == dom]
    print(f"\n========================================================")
    print(f"DOMAIN: {dom} ({len(tasks)} tasks)")
    print(f"========================================================")
    for t in tasks:
        print(f"Day {t['day_number']} (day_id={t['day_id']}) [Task {t['id']}: {t['task_key']}] '{t['title']}'")
        print(f"  Day title in DB: {t['day_title']}")
        print(f"  Requires concepts: {t['requires_concepts']}")
        print(f"  Hints: {t['hints_count']} | Attempts: {t['attempts_count']}")
        print(f"  Statement preview: {t['statement_preview'][:120]}...")
        if t["issues"]:
            print(f"  Deficiencies ({len(t['issues'])}):")
            for iss in t["issues"]:
                print(f"    - {iss}")
        else:
            print("  CLEAN")
