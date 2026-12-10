import json
import sqlite3

conn = sqlite3.connect("backend/opportunity.db")
conn.row_factory = sqlite3.Row
cur = conn.cursor()

with open("scratch/task_audit_results.json") as f:
    audit_data = json.load(f)

# Group by domain
domains = {}
for t in audit_data:
    domains.setdefault(t["domain_name"], []).append(t)

print("=" * 80)
print("PHASE 2B: PRACTICAL TASK INVENTORY AND QUALITY AUDIT SUMMARY")
print("=" * 80)

total_tasks = len(audit_data)
leakage_count = sum(1 for t in audit_data if any("identical to reference solution" in iss for iss in t["issues"]))
full_impl_count = sum(1 for t in audit_data if any("without student action points" in iss for iss in t["issues"]))
legacy_concepts_count = sum(1 for t in audit_data if any("legacy or unmatched" in iss for iss in t["issues"]))
no_hints_count = sum(1 for t in audit_data if t["hints_count"] == 0)
few_hints_count = sum(1 for t in audit_data if 0 < t["hints_count"] < 3)
generic_crit_count = sum(1 for t in audit_data if any("Generic verification" in iss for iss in t["issues"]))
boilerplate_stmt_count = sum(1 for t in audit_data if any("Boilerplate statement" in iss for iss in t["issues"]))

print(f"\nTotal pilot practical tasks: {total_tasks}")
print(f"Tasks with solution leakage (starter == ref_sol): {leakage_count} ({leakage_count/total_tasks*100:.1f}%)")
print(f"Tasks with starter code containing full implementation: {full_impl_count} ({full_impl_count/total_tasks*100:.1f}%)")
print(f"Tasks referencing legacy / archived concepts: {legacy_concepts_count} ({legacy_concepts_count/total_tasks*100:.1f}%)")
print(f"Tasks with 0 hints: {no_hints_count} ({no_hints_count/total_tasks*100:.1f}%)")
print(f"Tasks with < 3 hints: {few_hints_count} ({few_hints_count/total_tasks*100:.1f}%)")
print(f"Tasks with generic verification criteria: {generic_crit_count} ({generic_crit_count/total_tasks*100:.1f}%)")
print(f"Tasks with boilerplate statements: {boilerplate_stmt_count} ({boilerplate_stmt_count/total_tasks*100:.1f}%)")

for dname, dtasks in domains.items():
    print(f"\n------------------------------------------------------------")
    print(f"{dname}: {len(dtasks)} tasks across 14 days")
    print(f"------------------------------------------------------------")
    d_leakage = sum(1 for t in dtasks if any("identical to reference solution" in iss for iss in t["issues"]))
    d_legacy = sum(1 for t in dtasks if any("legacy or unmatched" in iss for iss in t["issues"]))
    d_no_hints = sum(1 for t in dtasks if t["hints_count"] == 0)
    print(f"  Solution leakage: {d_leakage} / {len(dtasks)}")
    print(f"  Legacy concepts referenced: {d_legacy} / {len(dtasks)}")
    print(f"  Zero hints: {d_no_hints} / {len(dtasks)}")

conn.close()
