# NMEA Lens

Inspect captured NMEA 0183 text logs locally. NMEA Lens checks sentence framing and XOR checksums, counts talkers and sentence types, and extracts basic position/fix summaries from common RMC and GGA records.

![NMEA Lens signal](assets/signal.svg)

## Features
- Standard-library-only Python CLI; works offline.
- Counts sentence types and talker IDs.
- Reports malformed lines and checksum mismatches.
- Extracts coordinates and selected fields from RMC/GGA records.
- Human-readable or JSON output.

## Run
Python 3.9 or newer:

```bash
python3 main.py capture.nmea
python3 main.py capture.nmea --json > report.json
```

Run tests:

```bash
python3 -m unittest discover -s tests -v
```

Input is a plain-text capture with one sentence per line. The tool does not connect to instruments or transmit data. Extracted values are diagnostic summaries only, not operational guidance.

## Layout
- `main.py` — parser and report generator
- `tests/` — unit tests
- `assets/signal.svg` — animated README illustration

## Contributing
Include a small sanitized sample and expected result when reporting parser issues.

## License
MIT. See [LICENSE](LICENSE).
