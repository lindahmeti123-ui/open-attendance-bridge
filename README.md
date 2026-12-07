# OpenAttendance Bridge

Early-stage, MIT-licensed Python toolkit for converting attendance exports into consistent, deduplicated records suitable for HR integration pipelines.

## Why this project exists

Attendance systems often export data in vendor-specific formats. HR developers need a predictable intermediate representation before integrating records with payroll, reporting or HR platforms. This project begins with a small, vendor-neutral CSV normalization tool. It does not calculate payroll or infer missing attendance events.

## Current capabilities (v0.1.0)

- Import CSV files containing employee identifiers and ISO 8601 timestamps.
- Convert timestamps to UTC using explicit offsets or a configured IANA timezone.
- Reject ambiguous local timestamps instead of guessing during daylight-saving transitions.
- Remove exact normalized duplicates and generate deterministic event identifiers.
- Export normalized JSON or CSV without overwriting existing output files.
- Run locally with Python 3.10+; automated tests and a GitHub Actions workflow are included.

## Quick start

```sh
python -m pip install .
attendance-bridge examples/attendance.csv events.json --timezone Europe/Belgrade
```

The example contains synthetic data only. It produces three unique events. For CSV output:

```sh
attendance-bridge examples/attendance.csv events.csv --timezone Europe/Belgrade --format csv
```

### CSV input schema

| Column | Required | Description |
| --- | --- | --- |
| employee_id | Yes | Employee identifier, preserved as text |
| timestamp | Yes | ISO 8601 date/time, preferably with UTC offset |
| device_id | No | Source device identifier |
| event_type | No | `in`, `out`, or `unknown` (default) |

Deduplication is based on the complete normalized event, not merely employee and time. Events from distinct devices are preserved. No network requests are performed. The tool processes records in memory and is currently intended for modest exports.

## Development

```sh
python -m pip install -e .
python -m unittest discover -s tests -v
```

## Roadmap (not implemented yet)

- Read-only SQL Server import adapter for configurable attendance schemas.
- Vendor-specific import mappings, including Anviz/CrossChex exports.
- Authenticated REST delivery with retries and idempotency.
- Streaming and persistent synchronization checkpoints for larger deployments.

Direct biometric hardware connectivity, live SQL Server synchronization and REST delivery are not supported in this initial version. No production deployment or third-party adoption is claimed.

## Privacy and security

Attendance records are personal data. Use only authorized exports, restrict access to input and output files, and never commit real employee records or credentials. The project does not collect fingerprint templates, face images or passwords. CSV outputs contain raw identifiers; treat them as data when importing into spreadsheet software. Use synthetic records in public issues and tests.

## Contributing

Issues and pull requests are welcome. Please use synthetic sample data, explain the integration use case, and include tests for behavior changes. Do not submit proprietary code or personal data.

## License

MIT. See the repository's LICENSE file.
