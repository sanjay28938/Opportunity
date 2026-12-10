import sqlite3

conn = sqlite3.connect('backend/opportunity.db')
cur = conn.cursor()
cur.execute('''
    SELECT dt.id, dt.day_id, cd.day_number, cd.title as day_title, cur_w.domain_id, dom.name as dom_name, dt.task_key, dt.title
    FROM day_tasks dt
    JOIN curriculum_days cd ON dt.day_id = cd.id
    JOIN curriculum_weeks cur_w ON cd.week_id = cur_w.id
    JOIN domains dom ON cur_w.domain_id = dom.id
    WHERE cur_w.domain_id IN (1, 2, 3, 4, 5) AND cd.day_number <= 14
    ORDER BY cur_w.domain_id, cd.day_number, dt.order_index, dt.id
''')
rows = cur.fetchall()
print(f'Total pilot tasks found: {len(rows)}')
by_dom = {}
for r in rows:
    dom = r[5]
    by_dom.setdefault(dom, []).append(r)
for dom, tasks in by_dom.items():
    print(f'{dom}: {len(tasks)} tasks (IDs {tasks[0][0]}..{tasks[-1][0]})')
    for t in tasks:
        print(f"  Day {t[2]} (day_id={t[1]}): task_id={t[0]}, key={t[6]}, title={t[7]}")
conn.close()
