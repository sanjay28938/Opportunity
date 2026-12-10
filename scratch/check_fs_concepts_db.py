import sqlite3
conn = sqlite3.connect('backend/opportunity.db')
cur = conn.cursor()
cur.execute('''
    SELECT cd.id, cd.day_number, cw.week_number, cd.title
    FROM curriculum_days cd
    JOIN curriculum_weeks cw ON cd.week_id = cw.id
    WHERE cw.domain_id = 3 AND cw.week_number IN (1, 2)
    ORDER BY cw.week_number, cd.day_number
''')
for day in cur.fetchall():
    day_id = day[0]
    cur.execute("SELECT id, title, status FROM concepts WHERE day_id = ? AND status != 'archived' ORDER BY order_index", (day_id,))
    concepts = cur.fetchall()
    print(f"Day {day[1]} (day_id={day_id}): {day[3]}")
    for c in concepts:
        print(f"   {c[0]}: {c[1]}")
conn.close()
