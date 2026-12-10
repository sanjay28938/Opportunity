import sqlite3

conn = sqlite3.connect('backend/opportunity.db')
cur = conn.cursor()

for cid in ['d1_w1d1_c1', 'd1_w1d1_c2', 'd1_w1d1_c3', 'd1_w1d2_c1', 'd1_w1d2_c2', 'd1_w1d2_c3', 'd1_w1d3_c1', 'd1_w1d3_c2', 'd1_w1d3_c3', 'd1_w1d4_c1', 'd1_w1d4_c2', 'd1_w1d4_c3', 'd1_w1d5_c1', 'd1_w1d5_c2', 'd1_w1d5_c3', 'd4_w1d1_c1', 'd4_w1d1_c2', 'd4_w1d1_c3', 'd4_w1d1_c4']:
    cur.execute("SELECT id, title, day_id FROM concepts WHERE id = ?", (cid,))
    row = cur.fetchone()
    print(row)

conn.close()
