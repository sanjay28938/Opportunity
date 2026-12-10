import sqlite3

conn = sqlite3.connect('backend/opportunity.db')
cur = conn.cursor()

domains = [
    (2, "Python Developer"),
    (1, "Java Developer"),
    (3, "Full Stack Web Developer"),
    (4, "Data Analyst"),
    (5, "Forward Deployed Engineer")
]

for dom_id, dom_name in domains:
    print(f"\n==================== {dom_name} (Domain {dom_id}) ====================")
    cur.execute("""
        SELECT cw.id, cw.week_number, cd.id, cd.day_number, cd.title
        FROM curriculum_weeks cw
        JOIN curriculum_days cd ON cd.week_id = cw.id
        WHERE cw.domain_id = ? AND cw.week_number IN (1, 2)
        ORDER BY cw.week_number, cd.day_number
    """, (dom_id,))
    days = cur.fetchall()
    print(f"Total days in weeks 1-2: {len(days)}")
    for cw_id, w_num, cd_id, d_num, title in days:
        abs_day = (w_num - 1) * 7 + d_num
        cur.execute("""
            SELECT id, task_key, task_type, title, order_index
            FROM day_tasks
            WHERE day_id = ?
            ORDER BY order_index, id
        """, (cd_id,))
        tasks = cur.fetchall()
        print(f"  Day {abs_day} (W{w_num}D{d_num}, day_id={cd_id}): {title} -> {len(tasks)} tasks")
        for tid, tkey, ttype, ttitle, oidx in tasks:
            print(f"    Task ID {tid} (order {oidx}): [{ttype}] {ttitle} (key: {tkey})")

conn.close()
