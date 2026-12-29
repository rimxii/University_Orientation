DEFAULT REASONING - UNIVERSITY ORIENTATION

1. Put default_reasoning.py, default_rules.json, and your existing student_profiles.csv
   in the same folder. The script also checks a data/ subfolder.
2. Install pandas:
       pip install pandas openpyxl
3. Run:
       python default_reasoning.py

Outputs are written to results/:
- classical_comparison.csv: average-only baseline allocation
- default_allocation.csv: allocation after repeated-years exception
- changed_capacity_scenario.csv: reallocation after illustrative quota update

IMPORTANT MODELLING NOTES
- The average >= 10 condition is treated as an existing academic prerequisite,
  not as one of the default rules.
- Repeated years >= 2 triggers a two-position ranking penalty. This is an
  illustrative rule selected for the project, not an official regulation.
- The existing profile data has interest scores, not ordered preferences.
  Therefore, the script temporarily uses descending interest as a proxy.
- Transfer priority and reserved seats are not assumed automatically. They
  require verified policy facts and explicit dataset fields.
- Missing annual averages are not ranked. Do not convert UNKNOWN to zero.
- Seat quotas in the JSON are illustrative and should be replaced with the
  actual project values agreed by the team.
