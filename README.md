# Student job board — application analysis

## Run the work
Use Python 3 with pandas and matplotlib. From this folder:

```sh
python -m pip install -r requirements.txt
python analysis.py
```

The script reads the original supplied synthetic CSV, prints the results and regenerates four summary CSVs and the single chart. The manager's note is in `manager_note.md`.

## Cleaning and method
- Removed six exact duplicate rows (1,206 to 1,200). Application IDs are unique afterward.
- Standardised nine work-mode values (Remote, Hybrid, On-site) to the existing lowercase convention.
- Labelled 15 missing sources as `unknown`; retained those applications in other analyses. Unknown is not a real acquisition channel and is not considered when naming a winner.
- Parsed dates and checked date range, step counts, nonnegative stipends and reply times, yes/no outcomes and funnel consistency. No further corrections were needed.
- Retained 234 blank reply times as no recorded reply. Did not substitute zero or estimate reply times.
- Hiring and shortlisting rates use all unique applications in the relevant group as denominator. Paid means stipend greater than zero. Reply mean and median use only observed replies; no-reply percentages use all applications in each pay group.
- Category/source combinations without applications are absent, not zero-rate observations. Small samples are reported rather than suppressed; the comparisons are descriptive, not causal. No observation cutoff was supplied, so no-reply rates are not permanent nonresponse estimates.
- Paid/unpaid differences are practically substantial, but may reflect differences in employer mix, role category or follow-up time. No causal adjustment was attempted.

## Tool disclosure
ChatGPT was used to inspect the supplied CSV, write and run the Python analysis, generate the chart, and draft the manager note and README. During preparation the analysis was checked against grouped counts, duplicates were removed, labels were standardised, and missing sources and reply times were handled as described above. No external or personal data was used. No applicant-authored edits are claimed.
