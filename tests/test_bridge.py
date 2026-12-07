import json
import tempfile
import unittest
from pathlib import Path
from zoneinfo import ZoneInfo
from open_attendance_bridge.bridge import read_events, export_events, normalize_timestamp
from open_attendance_bridge.cli import main


class BridgeTests(unittest.TestCase):
    def setUp(self):
        self.temp = tempfile.TemporaryDirectory()
        self.addCleanup(self.temp.cleanup)
        self.root = Path(self.temp.name)
        self.source = self.root / 'input.csv'
        self.source.write_text('employee_id,timestamp,device_id,event_type\nA,2026-11-20T08:00:00,D,in\nA,2026-11-20T07:00:00Z,D,in\nA,2026-11-20T16:00:00,D,out\n', encoding='utf-8')

    def test_deduplication_and_utc(self):
        events = read_events(self.source, 'Europe/Belgrade')
        self.assertEqual(len(events), 2)
        self.assertEqual(events[0]['timestamp'], '2026-11-20T07:00:00Z')
        self.assertEqual(events, read_events(self.source, 'Europe/Belgrade'))

    def test_export_json(self):
        events = read_events(self.source)
        output = self.root / 'events.json'
        export_events(events, output, 'json')
        self.assertEqual(json.loads(output.read_text()), events)
        with self.assertRaises(FileExistsError):
            export_events(events, output, 'json')

    def test_export_csv(self):
        output = self.root / 'events.csv'
        events = read_events(self.source)
        export_events(events, output, 'csv')
        self.assertIn('event_id', output.read_text())

    def test_invalid_row(self):
        self.source.write_text('employee_id,timestamp\n,invalid\n')
        with self.assertRaisesRegex(ValueError, 'row 2'):
            read_events(self.source)

    def test_ambiguous_time(self):
        with self.assertRaises(ValueError):
            normalize_timestamp('2026-10-25T02:30:00', ZoneInfo('Europe/Belgrade'))

    def test_cli(self):
        output = self.root / 'out.json'
        self.assertEqual(main([str(self.source), str(output), '--timezone', 'Europe/Belgrade']), 0)
        self.assertEqual(len(json.loads(output.read_text())), 2)


if __name__ == '__main__':
    unittest.main()
