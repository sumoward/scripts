import os
import sys
import tempfile
import unittest
import zipfile

sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), os.pardir))

import parse_log

SAMPLE_LOG = (
    b"(08/07/14 14:22:33 BST) 14:22:19.317 - 2557045: PLATFORM LOG: [pid 4194306] NETWORKD: authenticated AP\r\n"
    b"(08/07/14 14:25:04 BST) 14:24:51.135 - 2708863: <@@xMtM0sQWa/ZWicA9BEGiTUg22ETMBhjCxuXX=\r\n"
    b"(08/07/14 14:25:04 BST) 14:24:51.138 - 2708866: ^^3                      39635360 6.28 <@@yB24H2dsz==\r\n"
    b"(08/07/14 14:25:04 BST) 14:24:51.141 - 2708869: VKillSpeech called with killType 0 \xe9\r\n"
    b"(08/07/14 14:25:04 BST) 14:24:51.143 - 2708871: bare\rcarriage return\n"
)

EXPECTED_CLEANED = (
    b"08/07/14,14:22:19.317,: PLATFORM LOG: [pid 4194306] NETWORKD: authenticated AP\r\n"
    b"08/07/14,14:24:51.135,"
    b"08/07/14,14:24:51.138,"
    b"08/07/14,14:24:51.141,: VKillSpeech called with killType 0 \xe9\r\n"
    b"08/07/14,14:24:51.143,: bare\rcarriage return\n"
)


class ParseLogTest(unittest.TestCase):
    def setUp(self):
        self._cwd = os.getcwd()
        self._tmp = tempfile.TemporaryDirectory()
        os.chdir(self._tmp.name)

    def tearDown(self):
        os.chdir(self._cwd)
        self._tmp.cleanup()

    def test_clean_line_strips_noise(self):
        self.assertEqual(parse_log.clean_line(': <@@abc\n'), '')
        self.assertEqual(parse_log.clean_line(': ^^3 foo\n'), '')
        self.assertEqual(parse_log.clean_line(': VKillSpeech\n'), ': VKillSpeech\n')

    def test_main_writes_cleaned_log_and_zip(self):
        with open('log.txt', 'wb') as f:
            f.write(SAMPLE_LOG)

        parse_log.main()

        with open('cleaned_log.txt', 'rb') as f:
            self.assertEqual(f.read(), EXPECTED_CLEANED)
        with zipfile.ZipFile('cleaned_log.zip') as zf:
            self.assertEqual(zf.namelist(), ['cleaned_log.txt'])
            self.assertEqual(zf.read('cleaned_log.txt'), EXPECTED_CLEANED)


if __name__ == '__main__':
    unittest.main()
