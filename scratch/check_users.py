import sqlite3
conn = sqlite3.connect("backend/opportunity.db")
cur = conn.cursor()
cur.execute("SELECT DISTINCT role FROM users")
print("Roles:", cur.fetchall())
cur.execute("SELECT id, email, role FROM users LIMIT 5")
print("Sample users:", cur.fetchall())
conn.close()
