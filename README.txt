UNIVERSITY ORIENTATION — CLASSICAL REASONING

Files:
- student_profiles.xlsx: the 10 student profiles used by the program.
- classical_rules.json: thresholds, essential subjects and seat quotas.
- classical_reasoning.py: classical eligibility, ranking and allocation.
- results/: generated CSV results after execution.

Run:
1. Install dependencies:
   pip install pandas openpyxl
2. Open a terminal in this folder.
3. Run:
   python classical_reasoning.py

Current model:
- Annual average >= 10.
- Each essential subject for the specialty >= 10.
- Interest score >= 5/10.
- Eligible students are ranked by annual average, descending.
- Seats are allocated in ranking order, trying preferences one by one.
- Repeated years do not affect classical ranking.
- Missing required information produces UNKNOWN, not automatic rejection.

IMPORTANT ASSUMPTIONS:
- The profile file contains interest scores, not explicit ordered preferences.
  For this first runnable version, preference order is inferred by sorting the
  three interest scores from highest to lowest.
- Seat quotas IA=3, SE=4, CYBER=3 are provisional example quotas. Change them
  in classical_rules.json when the project quota is decided.
- Students with UNKNOWN eligibility are not allocated automatically.
