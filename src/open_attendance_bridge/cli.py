import argparse
import sys
from pathlib import Path
from zoneinfo import ZoneInfoNotFoundError
from .bridge import read_events, export_events


def main(argv=None):
    parser = argparse.ArgumentParser(description='Normalize attendance CSV exports')
    parser.add_argument('input', type=Path)
    parser.add_argument('output', type=Path)
    parser.add_argument('--timezone', default='UTC', help='IANA timezone for timestamps without an offset')
    parser.add_argument('--format', choices=['json', 'csv'], default='json')
    args = parser.parse_args(argv)
    try:
        events = read_events(args.input, args.timezone)
        export_events(events, args.output, args.format)
    except (ValueError, OSError, ZoneInfoNotFoundError) as exc:
        print(f'Error: {exc}', file=sys.stderr)
        return 1
    print(f'Exported {len(events)} unique attendance events.')
    return 0


if __name__ == '__main__':
    raise SystemExit(main())
