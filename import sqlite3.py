import sqlite3
topic = input("Enter a topic to save: ").strip()
if not topic:
    raise ValueError("Topic cannot be empty")
with sqlite3.connect("opportunities.db") as conn:
    conn.execute("""CREATE TABLE IF NOT EXISTS saved_topics (
        id INTEGER PRIMARY KEY AUTOINCREMENT, topic TEXT NOT NULL)""")
    conn.execute("INSERT INTO saved_topics (topic) VALUES (?)", (topic,))
    rows = conn.execute("SELECT id, topic FROM saved_topics ORDER BY id").fetchall()
print(rows)


import csv, logging
from pathlib import Path
from datetime import datetime
Path("logs").mkdir(exist_ok=True)
logging.basicConfig(filename="logs/topic_report.log", level=logging.INFO)
source = Path("input/topics.csv")
output = Path("output"); output.mkdir(exist_ok=True)
try:
    with source.open("r", newline="", encoding="utf-8") as f:
        rows = list(csv.DictReader(f))
    topics = [r["topic"].strip() for r in rows if r.get("topic", "").strip()]
    report = output / "topic_summary.txt"
    report.write_text(
        f"Generated: {datetime.now().isoformat()}\\nTotal topics: {len(topics)}\\n"
        + "\\n".join(topics), encoding="utf-8")
    logging.info("Report generated with %d topics", len(topics))
    print("Report:", report)
except (FileNotFoundError, KeyError, OSError) as err:
    logging.exception("Report generation failed")
    print("Could not generate report:", err)