import csv
import hashlib
import json
from datetime import datetime, timezone
from pathlib import Path
from zoneinfo import ZoneInfo

FIELDS = ('employee_id', 'timestamp', 'device_id', 'event_type')
EVENTS = {'in', 'out', 'unknown'}


def normalize_timestamp(value: str, zone: ZoneInfo) -> str:
    dt = datetime.fromisoformat(value.strip().replace('Z', '+00:00'))
    if dt.tzinfo is None:
        first = dt.replace(tzinfo=zone, fold=0)
        second = dt.replace(tzinfo=zone, fold=1)
        if first.utcoffset() != second.utcoffset():
            raise ValueError('Ambiguous or nonexistent local time; supply an explicit UTC offset')
        dt = first
    return dt.astimezone(timezone.utc).isoformat().replace('+00:00', 'Z')


def read_events(path: Path, source_timezone: str = 'UTC') -> list[dict]:
    zone = ZoneInfo(source_timezone)
    events = {}
    with path.open(encoding='utf-8-sig', newline='') as f:
        reader = csv.DictReader(f)
        if not {'employee_id', 'timestamp'}.issubset(reader.fieldnames or []):
            raise ValueError('CSV must contain employee_id and timestamp columns')
        for number, row in enumerate(reader, 2):
            try:
                employee = (row.get('employee_id') or '').strip()
                if not employee:
                    raise ValueError('Missing employee_id')
                event = {
                    'employee_id': employee,
                    'timestamp': normalize_timestamp(row.get('timestamp') or '', zone),
                    'device_id': (row.get('device_id') or '').strip(),
                    'event_type': (row.get('event_type') or 'unknown').strip().lower(),
                }
                if event['event_type'] not in EVENTS:
                    raise ValueError('event_type must be in, out, or unknown')
                key = json.dumps(event, sort_keys=True, ensure_ascii=False, separators=(',', ':'))
                event['event_id'] = hashlib.sha256(key.encode('utf-8')).hexdigest()
                events[event['event_id']] = event
            except ValueError as exc:
                raise ValueError(f'CSV row {number}: {exc}') from exc
    return sorted(events.values(), key=lambda e: (e['timestamp'], e['event_id']))


def export_events(events: list[dict], output: Path, fmt: str) -> None:
    # Exclusive creation avoids replacing existing files by mistake.
    if fmt not in {'json', 'csv'}:
        raise ValueError('Unsupported export format')
    with output.open('x', encoding='utf-8', newline='') as f:
        if fmt == 'json':
            json.dump(events, f, indent=2, ensure_ascii=False)
            f.write('\n')
        else:
            writer = csv.DictWriter(f, fieldnames=(*FIELDS, 'event_id'))
            writer.writeheader()
            writer.writerows(events)
