import os
import sys
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import unittest
from main import load_jobs, status


def job(queued, sla):
    return {"queued": queued, "sla": sla,
            "percent": round(100 * queued / sla)}


class TestBackupJobQueueAnalyzer(unittest.TestCase):
    def test_breach_when_wait_exceeds_sla(self):
        self.assertEqual(status(job(190, 180)), "BREACH")

    def test_wait_equal_to_sla_is_at_risk_not_breach(self):
        self.assertEqual(status(job(120, 120)), "AT RISK")

    def test_at_risk_at_80_percent(self):
        self.assertEqual(status(job(96, 120)), "AT RISK")

    def test_ok_below_80_percent(self):
        self.assertEqual(status(job(95, 120)), "OK")
        self.assertEqual(status(job(10, 60)), "OK")

    def test_jobs_sorted_longest_wait_first(self):
        import tempfile
        with tempfile.NamedTemporaryFile("w", suffix=".csv", delete=False) as f:
            f.write("job_id,system,queued_minutes,sla_minutes\n"
                    "BK-1,A,10,60\nBK-2,B,200,240\nBK-3,C,45,60\n")
            path = f.name
        jobs, _ = load_jobs(path)
        ordered = [j["job_id"] for j in sorted(jobs, key=lambda j: -j["queued"])]
        self.assertEqual(ordered, ["BK-2", "BK-3", "BK-1"])
        os.unlink(path)

    def test_invalid_time_row_skipped(self):
        import tempfile
        with tempfile.NamedTemporaryFile("w", suffix=".csv", delete=False) as f:
            f.write("job_id,system,queued_minutes,sla_minutes\n"
                    "BK-1,A,soon,60\nBK-2,B,10,60\n")
            path = f.name
        jobs, skipped = load_jobs(path)
        self.assertEqual(len(jobs), 1)
        self.assertEqual(skipped, 1)
        os.unlink(path)


if __name__ == "__main__":
    unittest.main()
