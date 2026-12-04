"""Analyse backup job queue wait times against their SLA, from a CSV.

Usage: python3 main.py sample-jobs.csv
The CSV holds: job_id, system, queued_minutes, sla_minutes. A job is
BREACH when it waited longer than its SLA, AT RISK when it waited 80%
or more of its SLA, otherwise OK. Jobs are listed longest wait first.
Rows with non-numeric times are reported and skipped.
"""
import argparse
import csv
import sys

AT_RISK_PERCENT = 80


def load_jobs(path):
    jobs = []
    skipped = 0
    with open(path, newline="", encoding="utf-8") as f:
        for row in csv.DictReader(f):
            try:
                queued = int(row["queued_minutes"])
                sla = int(row["sla_minutes"])
            except (KeyError, TypeError, ValueError):
                skipped += 1
                continue
            if sla <= 0:
                skipped += 1
                continue
            jobs.append({
                "job_id": row["job_id"], "system": row["system"],
                "queued": queued, "sla": sla,
                "percent": round(100 * queued / sla),
            })
    return jobs, skipped


def status(job):
    if job["queued"] > job["sla"]:
        return "BREACH"
    if job["percent"] >= AT_RISK_PERCENT:
        return "AT RISK"
    return "OK"


def main(argv=None):
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("path", help="backup jobs CSV file")
    args = parser.parse_args(argv)
    jobs, skipped = load_jobs(args.path)
    print(f"Backup job queue analysis: {len(jobs)} jobs")
    for job in sorted(jobs, key=lambda j: (-j["queued"], j["job_id"])):
        print(f"{job['job_id']} {job['system']}: waited {job['queued']} of "
              f"{job['sla']} SLA minutes ({job['percent']}%)"
              f" - {status(job)}")
    counts = {v: sum(1 for j in jobs if status(j) == v)
              for v in ("BREACH", "AT RISK", "OK")}
    print(f"{counts['BREACH']} breached, {counts['AT RISK']} at risk, "
          f"{counts['OK']} OK.")
    if skipped:
        print(f"Skipped {skipped} row(s) with unreadable or zero SLA times.", file=sys.stderr)
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
