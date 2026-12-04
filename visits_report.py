import csv
from pathlib import Path
from datetime import date
source = Path("input/visits.csv")
output = Path("output")
output.mkdir(parents=True, exist_ok=True)
with source.open(newline="", encoding="utf-8") as file:
    rows = list(csv.DictReader(file))
total_visits = len(rows)
report = output / "daily_summary.txt"
report.write_text(f"Date: {date.today()}\n"f"Total visits: {total_visits}\n",encoding="utf-8")
print("Report saved:", report)