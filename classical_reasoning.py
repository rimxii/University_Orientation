import json
from pathlib import Path
import pandas as pd

ROOT = Path(__file__).resolve().parent
PROFILES_FILE = ROOT / "student_profiles.xlsx"
RULES_FILE = ROOT / "classical_rules.json"


def load_data():
    students = pd.read_excel(PROFILES_FILE, sheet_name="Student Profiles")
    with open(RULES_FILE, encoding="utf-8") as file:
        rules = json.load(file)
    return students, rules


def is_number(value):
    return pd.notna(value) and isinstance(value, (int, float))


def check_specialty(row, specialty, rules):
    """Return ELIGIBLE, INELIGIBLE or UNKNOWN, with an explanation."""
    config = rules["specialties"][specialty]
    avg = row["annual_average"]
    interest = row[config["interest_column"]]

    if pd.isna(avg) or pd.isna(interest):
        return "UNKNOWN", "Missing average or interest information"

    if avg < rules["minimum_annual_average"]:
        return "INELIGIBLE", "Annual average below minimum"

    if interest < rules["minimum_interest"]:
        return "INELIGIBLE", "Interest below minimum"

    missing_subjects = [
        subject for subject in config["essential_subjects"]
        if pd.isna(row[subject])
    ]
    if missing_subjects:
        return "UNKNOWN", "Missing grades: " + ", ".join(missing_subjects)

    weak_subjects = [
        subject for subject in config["essential_subjects"]
        if row[subject] < rules["minimum_essential_grade"]
    ]
    if weak_subjects:
        return "INELIGIBLE", "Essential grade below minimum: " + ", ".join(weak_subjects)

    return "ELIGIBLE", "All classical conditions satisfied"


def get_preferences(row, rules):
    """
    The dataset has interest scores but no ordered preference columns.
    Until real preferences are added, rank specialties by interest score.
    """
    values = {}
    for specialty, config in rules["specialties"].items():
        value = row[config["interest_column"]]
        values[specialty] = value if pd.notna(value) else float("-inf")
    return sorted(values, key=values.get, reverse=True)


def main():
    students, rules = load_data()

    required = ["id", "name", "annual_average"]
    missing = [column for column in required if column not in students.columns]
    if missing:
        raise ValueError(f"Missing required columns: {missing}")

    eligibility_rows = []
    for _, student in students.iterrows():
        for specialty in rules["specialties"]:
            status, reason = check_specialty(student, specialty, rules)
            eligibility_rows.append({
                "id": student["id"],
                "name": student["name"],
                "specialty": specialty,
                "status": status,
                "reason": reason
            })

    eligibility = pd.DataFrame(eligibility_rows)

    # Classical ranking: annual average only; repeated years do not change ranking.
    ranking = students.sort_values(
        by=["annual_average", "id"],
        ascending=[False, True]
    ).reset_index(drop=True)
    ranking["rank"] = ranking.index + 1

    seats_left = dict(rules["seat_quotas"])
    allocation = []

    for _, student in ranking.iterrows():
        preferences = get_preferences(student, rules)
        assigned = None
        decision = "No accessible specialty with available seats"

        for specialty in preferences:
            status, reason = check_specialty(student, specialty, rules)
            if status == "ELIGIBLE" and seats_left[specialty] > 0:
                assigned = specialty
                seats_left[specialty] -= 1
                decision = f"Assigned by preference order; {reason}"
                break

        allocation.append({
            "rank": int(student["rank"]),
            "id": student["id"],
            "name": student["name"],
            "annual_average": student["annual_average"],
            "preferences_used": " > ".join(preferences),
            "assigned_specialty": assigned or "Not assigned",
            "decision": decision
        })

    output_dir = ROOT / "results"
    output_dir.mkdir(exist_ok=True)
    eligibility.to_csv(output_dir / "classical_eligibility.csv", index=False)
    pd.DataFrame(allocation).to_csv(output_dir / "classical_allocation.csv", index=False)
    ranking.to_csv(output_dir / "classical_ranking.csv", index=False)

    print("\\n=== CLASSICAL ELIGIBILITY ===")
    print(eligibility.to_string(index=False))
    print("\\n=== RANKING AND ALLOCATION ===")
    print(pd.DataFrame(allocation).to_string(index=False))
    print("\\nRemaining seats:", seats_left)
    print(f"\\nResults saved in: {output_dir}")


if __name__ == "__main__":
    main()
