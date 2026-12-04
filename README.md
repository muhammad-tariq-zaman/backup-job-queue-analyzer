# backup-job-queue-analyzer

Analyse backup job queue wait times against SLA from a CSV: BREACH, AT RISK (80%+ of SLA) or OK, longest wait first.

Sample input is included (sample-jobs.csv).

## How to run

```sh
python3 main.py sample-jobs.csv
```

## Example output

```
Backup job queue analysis: 6 jobs
BK-104 Web Server: waited 200 of 240 SLA minutes (83%) - AT RISK
BK-101 File Server: waited 190 of 180 SLA minutes (106%) - BREACH
BK-105 ERP System: waited 130 of 120 SLA minutes (108%) - BREACH
BK-102 Mail Server: waited 100 of 120 SLA minutes (83%) - AT RISK
BK-103 Database: waited 45 of 60 SLA minutes (75%) - OK
BK-106 Print Server: waited 10 of 60 SLA minutes (17%) - OK
2 breached, 2 at risk, 2 OK.
```

Standard library only. Run the tests with `python3 -m unittest discover`.
