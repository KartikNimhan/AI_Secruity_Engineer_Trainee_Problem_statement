"""Task 2: fetch student test scores, compute average, draw a bar chart."""
import sys

import matplotlib
matplotlib.use("Agg")  # no GUI needed; saves to file
import matplotlib.pyplot as plt
import requests

API_URL = (
    "https://datasets-server.huggingface.co/rows"
    "?dataset=Cleanlab%2Fstudent-grades-demo&config=default&split=train&offset=0&length=10"
)
NAME_KEYS = ["name", "student", "student_name", "stud_ID"]
SCORE_KEYS = ["score", "test_score", "marks", "exam_1"]


def pick(record, keys):
    for k in keys:
        if k in record:
            return record[k]
    return None


def fetch_scores(url):
    resp = requests.get(url, timeout=10)
    resp.raise_for_status()
    data = resp.json()
    if isinstance(data, dict):
        if isinstance(data.get("rows"), list):
            data = data["rows"]
        else:
            data = next((v for v in data.values() if isinstance(v, list)), [])
    students = []
    for rec in data:
        if not isinstance(rec, dict):
            continue
        # Dataset Viewer wraps each record in a "row" object.
        if isinstance(rec.get("row"), dict):
            rec = rec["row"]
        name, score = pick(rec, NAME_KEYS), pick(rec, SCORE_KEYS)
        try:
            students.append((str(name), float(score)))
        except (TypeError, ValueError):
            continue  # skip malformed records
    return students


def plot(students, average, out="scores.png"):
    names = [s[0] for s in students]
    scores = [s[1] for s in students]
    fig, ax = plt.subplots(figsize=(9, 5))
    ax.bar(names, scores, color="steelblue")
    ax.axhline(average, color="red", linestyle="--", label=f"Average = {average:.2f}")
    ax.set_xlabel("Student")
    ax.set_ylabel("Test score")
    ax.set_title("Student Test Scores")
    ax.legend()
    plt.xticks(rotation=45, ha="right")
    fig.tight_layout()
    fig.savefig(out, dpi=150)
    return out


def main():
    url = sys.argv[1] if len(sys.argv) > 1 else API_URL
    try:
        students = fetch_scores(url)
    except requests.RequestException as e:
        sys.exit(f"API request failed: {e}")
    if not students:
        sys.exit("No valid score records found.")
    average = sum(s for _, s in students) / len(students)
    print(f"Students: {len(students)} | Average score: {average:.2f}")
    print(f"Chart saved to {plot(students, average)}")


if __name__ == "__main__":
    main()
