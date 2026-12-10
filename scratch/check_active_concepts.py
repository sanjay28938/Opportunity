import sqlite3

conn = sqlite3.connect('backend/opportunity.db')
cur = conn.cursor()

domains = [
    (1, "Java Developer"),
    (3, "Full Stack Web Developer"),
    (4, "Data Analyst"),
    (5, "Forward Deployed Engineer")
]

for dom_id, dom_name in domains:
    print(f"\n==================== {dom_name} (Domain {dom_id}) ====================")
    cur.execute("""
        SELECT cd.id, cd.day_number, cw.week_number, cd.title
        FROM curriculum_days cd
        JOIN curriculum_weeks cw ON cd.week_id = cw.id
        WHERE cw.domain_id = ? AND cw.week_number IN (1, 2)
        ORDER BY cw.week_number, cd.day_number
    """, (dom_id,))
    days = cur.fetchall()
    for cd_id, d_num, w_num, d_title in days:
        abs_day = (w_num - 1) * 7 + d_num
        cur.execute("""
            SELECT id, title, status
            FROM concepts
            WHERE day_id = ? AND status != 'archived'
            ORDER BY order_index, id
        """, (cd_id,))
        concepts = cur.fetchall()
        c_ids = [c[0] for c in concepts]
        print(f"Day {abs_day} (day_id={cd_id}): {d_title}")
        print(f"  Active concepts ({len(concepts)}): {c_ids}")

conn.close()
