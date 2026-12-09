import csv, json, tempfile, unittest
from pathlib import Path
import sys
sys.path.insert(0, str(Path(__file__).parents[1]))
import engagement_telemetry, purple_set_kit

class TelemetryTests(unittest.TestCase):
    def test_case_metrics_and_report(self):
        with tempfile.TemporaryDirectory() as d:
            root=Path(d)/'engagements'; purple_set_kit.init_case(root,'case-001','phishing-simulation')
            case=root/'case-001'
            (case/'metrics.json').write_text(json.dumps({'status':'complete','participants':4,'delivered':4,'reported':3,'verified':2,'detected':1,'escalated':1,'contained':1}))
            with (case/'timeline.csv').open('a',newline='') as f: csv.writer(f).writerow(['2026-01-01T00:00:00+00:00','detected','analyst','','low','triaged'])
            cases=engagement_telemetry.discover(root); summary=engagement_telemetry.aggregate(cases)
            self.assertEqual(summary['cases'],1); self.assertEqual(summary['totals']['reported'],3); self.assertEqual(cases[0]['scenario'],'phishing-simulation')
            self.assertIn('Engagement telemetry', engagement_telemetry.dashboard(summary,cases))

if __name__=='__main__': unittest.main()
