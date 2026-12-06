import unittest
from main import parse_line, analyze

class NmeaTests(unittest.TestCase):
    def test_checksum(self):
        item = parse_line("$GPGLL,4916.45,N,12311.12,W,225444,A,*1D")
        self.assertEqual(item["kind"], "sentence")
        self.assertTrue(item["checksum_ok"])

    def test_bad_line(self):
        self.assertEqual(parse_line("not nmea")["kind"], "invalid")

    def test_summary_counts(self):
        report = analyze(["", "broken", "$GPGLL,4916.45,N,12311.12,W,225444,A,*1D"])
        self.assertEqual(report["sentences"], 1)
        self.assertEqual(report["invalid_lines"], 1)

if __name__ == "__main__":
    unittest.main()
