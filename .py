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