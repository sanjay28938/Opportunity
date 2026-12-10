import json

with open("scratch/task_audit_results.json") as f:
    data = json.load(f)

print(f"Total audited tasks: {len(data)}")

by_domain = {}
for t in data:
    by_domain.setdefault(t["domain_name"], []).append(t)

for dom, tasks in by_domain.items():
    print(f"\n========================================================")
    print(f"DOMAIN: {dom} ({len(tasks)} tasks)")
    print(f"========================================================")
    for t in tasks:
        print(f"Day {t['day_number']} (day_id={t['day_id']}) [Task {t['id']}: {t['task_key']}] '{t['title']}'")
        print(f"  Order: {t['order_index']} | Hints: {t['hints_count']} | Attempts: {t['attempts_count']}")
        print(f"  Statement ({t['statement_length']} chars): {t['statement_preview'][:100]}...")
        if t["issues"]:
            print(f"  DEFICIENCIES ({len(t['issues'])}):")
            for iss in t["issues"]:
                print(f"    - {iss}")
        else:
            print("  CLEAN")
