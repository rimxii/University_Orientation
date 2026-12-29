
"""
University Orientation - Default Logic
Scenarios:
1. Repeated years exception
2. Sudden seat-capacity change
3. New transfer student arrives

Input: student_profiles.xlsx
Output: results/ folder
"""

import pandas as pd
from pathlib import Path

# =====================================================
# CONFIGURATION
# =====================================================

BASE_DIR = Path(__file__).resolve().parent
INPUT_FILE = BASE_DIR / "student_profiles.xlsx"
RESULTS_DIR = BASE_DIR / "results"

SEATS = {
    "IA": 3,
    "SE": 4,
    "CYBER": 3
}

SPECIALTY_REQUIREMENTS = {
    "IA": [
        "algorithms",
        "mathematics",
        "probability_statistics"
    ],
    "SE": [
        "algorithms",
        "programming",
        "software_engineering",
        "databases"
    ],
    "CYBER": [
        "networks",
        "systems_security"
    ]
}

INTEREST_COLUMNS = {
    "IA": "interest_ai",
    "SE": "interest_se",
    "CYBER": "interest_cyber"
}

NUMERIC_COLUMNS = [
    "annual_average",
    "number_of_repeats",
    "algorithms",
    "programming",
    "mathematics",
    "probability_statistics",
    "networks",
    "systems_security",
    "software_engineering",
    "databases",
    "english",
    "interest_ai",
    "interest_se",
    "interest_cyber"
]


# =====================================================
# LOAD DATA
# =====================================================

def load_students():
    if not INPUT_FILE.exists():
        raise FileNotFoundError(
            f"File not found: {INPUT_FILE}"
        )

    students = pd.read_excel(INPUT_FILE)

    required = [
        "name",
        "annual_average",
        "number_of_repeats"
    ]

    for column in required:
        if column not in students.columns:
            raise ValueError(
                f"Missing required column: {column}"
            )

    for column in NUMERIC_COLUMNS:
        if column in students.columns:
            students[column] = pd.to_numeric(
                students[column],
                errors="coerce"
            )

    return students


# =====================================================
# D1 - ELIGIBILITY
# =====================================================

def get_eligible_specialties(student):

    eligible = []

    average = student.get("annual_average")

    if pd.isna(average) or average < 10:
        return eligible

    for specialty, subjects in SPECIALTY_REQUIREMENTS.items():

        # Unknown grades cannot establish eligibility.
        if any(subject not in student.index for subject in subjects):
            continue

        grades = student[subjects]

        if grades.isna().any():
            continue

        if all(grades >= 10):
            eligible.append(specialty)

    return eligible


# =====================================================
# D2 - PREFERENCES
# =====================================================

def get_preferences(student, eligible):

    preferences = []

    for specialty in eligible:

        column = INTEREST_COLUMNS[specialty]
        score = student.get(column)

        if pd.isna(score):
            continue

        preferences.append((specialty, float(score)))

    # Highest interest score first.
    preferences.sort(
        key=lambda item: (
            -item[1],
            list(INTEREST_COLUMNS).index(item[0])
        )
    )

    return [specialty for specialty, score in preferences]


# =====================================================
# CLASSICAL RANKING
# =====================================================

def classical_ranking(students):

    ranking = students.sort_values(
        by="annual_average",
        ascending=False,
        kind="stable",
        na_position="last"
    ).reset_index(drop=True)

    ranking["classical_rank"] = range(
        1, len(ranking) + 1
    )

    return ranking


# =====================================================
# D4 - REPEATED YEARS EXCEPTION
# =====================================================

def apply_repeated_year_exception(ranking):

    result = ranking.copy()

    repeats = pd.to_numeric(
        result["number_of_repeats"],
        errors="coerce"
    )

    result["repeated_year_exception"] = (
        repeats >= 2
    ).fillna(False)

    # Keep the original ranking order.
    order = list(range(len(result)))

    # Move each qualifying student down one position.
    # Processing from bottom to top prevents cascading.
    repeaters = [
        i for i in range(len(result))
        if result.loc[i, "repeated_year_exception"]
    ]

    for original_position in reversed(repeaters):

        current_position = order.index(original_position)

        if current_position < len(order) - 1:

            order[current_position], order[current_position + 1] = (
                order[current_position + 1],
                order[current_position]
            )

    result = result.iloc[order].copy().reset_index(drop=True)

    result["default_rank"] = range(
        1, len(result) + 1
    )

    return result


# =====================================================
# D3 - ALLOCATION
# =====================================================

def allocate_students(ranking, seat_capacity):

    remaining_seats = seat_capacity.copy()
    allocations = []
    preferences_list = []

    for _, student in ranking.iterrows():

        eligible = get_eligible_specialties(student)
        preferences = get_preferences(student, eligible)

        preferences_list.append(
            ", ".join(preferences) if preferences else "None"
        )

        allocation = "Not allocated"

        for specialty in preferences:

            if remaining_seats.get(specialty, 0) > 0:

                allocation = specialty
                remaining_seats[specialty] -= 1
                break

        allocations.append(allocation)

    result = ranking.copy()

    result["preferences"] = preferences_list
    result["allocation"] = allocations

    return result, remaining_seats


# =====================================================
# COMPLETE DEFAULT REASONING
# =====================================================

def run_default_reasoning(students, seat_capacity):

    original_ranking = classical_ranking(students)

    default_ranking = apply_repeated_year_exception(
        original_ranking
    )

    allocated, remaining = allocate_students(
        default_ranking,
        seat_capacity
    )

    return allocated, remaining


# =====================================================
# SCENARIO 1 - REPEATED YEARS
# =====================================================

def scenario_repeated_years(students):

    print("\nSCENARIO 1: REPEATED YEARS EXCEPTION")

    classical = classical_ranking(students)

    default_result, remaining = run_default_reasoning(
        students,
        SEATS
    )

    columns = [
        "name",
        "annual_average",
        "number_of_repeats",
        "classical_rank",
        "default_rank",
        "repeated_year_exception",
        "allocation"
    ]

    print(
        default_result[columns].to_string(index=False)
    )

    default_result.to_csv(
        RESULTS_DIR / "default_allocation.csv",
        index=False
    )

    print("\nResults saved.")
    print("Remaining seats:", remaining)


# =====================================================
# SCENARIO 2 - SEAT CAPACITY CHANGES
# =====================================================

def scenario_capacity_change(students):

    print("\nSCENARIO 2: SEAT CAPACITY CHANGE")

    print("\nCurrent capacities:", SEATS)

    new_seats = {}

    for specialty in SEATS:

        value = input(
            f"New number of seats for {specialty} "
            f"(current {SEATS[specialty]}): "
        ).strip()

        if value == "":
            new_seats[specialty] = SEATS[specialty]
        else:
            try:
                new_seats[specialty] = max(0, int(value))
            except ValueError:
                print("Invalid value. Keeping current capacity.")
                new_seats[specialty] = SEATS[specialty]

    result, remaining = run_default_reasoning(
        students,
        new_seats
    )

    print("\nUPDATED ALLOCATIONS")

    print(
        result[
            ["name", "default_rank", "allocation"]
        ].to_string(index=False)
    )

    result.to_csv(
        RESULTS_DIR / "capacity_scenario.csv",
        index=False
    )

    print("\nRemaining seats:", remaining)
    print("Scenario results saved.")


# =====================================================
# SCENARIO 3 - NEW TRANSFER STUDENT
# =====================================================

def add_transfer_student(students):

    print("\nSCENARIO 3: NEW TRANSFER STUDENT")
    print("Enter the new student's information.")
    print("Press Enter to leave an unknown value blank.")

    new_student = {
        column: pd.NA for column in students.columns
    }

    # Automatically assign an ID if the dataset has one.
    if "id" in students.columns:

        numeric_ids = pd.to_numeric(
            students["id"],
            errors="coerce"
        )

        new_student["id"] = (
            int(numeric_ids.max()) + 1
            if numeric_ids.notna().any()
            else 1
        )

    # Ask for the student's name.
    while True:
        name = input("Student name: ").strip()

        if name:
            new_student["name"] = name
            break

        print("Name is required.")

    # Collect known numeric fields.
    for column in NUMERIC_COLUMNS:

        if column not in students.columns:
            continue

        value = input(f"{column}: ").strip()

        if value == "":
            continue

        try:
            new_student[column] = float(value)
        except ValueError:
            print(f"Invalid number for {column}. Keeping UNKNOWN.")

    # Collect any other existing fields.
    excluded = set(NUMERIC_COLUMNS + ["name", "id"])

    for column in students.columns:

        if column in excluded:
            continue

        value = input(f"{column}: ").strip()

        if value != "":
            new_student[column] = value

    # Add the transfer student without changing existing records.
    new_row = pd.DataFrame(
        [new_student],
        columns=students.columns
    )

    updated_students = pd.concat(
        [students, new_row],
        ignore_index=True
    )

    print(
        f"\n{new_student['name']} has been added."
    )

    # Recalculate ranking and allocations for everyone.
    result, remaining = run_default_reasoning(
        updated_students,
        SEATS
    )

    print("\nUPDATED ALLOCATIONS")

    print(
        result[
            [
                "name",
                "annual_average",
                "number_of_repeats",
                "default_rank",
                "allocation"
            ]
        ].to_string(index=False)
    )

    result.to_csv(
        RESULTS_DIR / "transfer_student_scenario.csv",
        index=False
    )

    # Save the updated student dataset separately.
    updated_students.to_excel(
        RESULTS_DIR / "students_with_transfer.xlsx",
        index=False
    )

    print("\nRemaining seats:", remaining)
    print("Updated results saved.")


# =====================================================
# MAIN MENU
# =====================================================

def main():

    RESULTS_DIR.mkdir(exist_ok=True)

    students = load_students()

    print("=" * 60)
    print("UNIVERSITY ORIENTATION - DEFAULT LOGIC")
    print("=" * 60)

    print("\n1. Run default reasoning")
    print("2. Test repeated-years exception")
    print("3. Test sudden seat-capacity change")
    print("4. Add a transfer student")

    choice = input("\nChoose a scenario (1-4): ").strip()

    if choice == "1":
        result, remaining = run_default_reasoning(
            students,
            SEATS
        )

        result.to_csv(
            RESULTS_DIR / "default_allocation.csv",
            index=False
        )

        print("\nDEFAULT ALLOCATION")
        print(
            result[
                ["name", "default_rank", "allocation"]
            ].to_string(index=False)
        )
        print("\nRemaining seats:", remaining)

    elif choice == "2":
        scenario_repeated_years(students)

    elif choice == "3":
        scenario_capacity_change(students)

    elif choice == "4":
        add_transfer_student(students)

    else:
        print("Invalid choice.")

    print("\nFinished.")


if __name__ == "__main__":
    main()
