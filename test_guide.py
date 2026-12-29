import unittest
import re
from pathlib import Path

root = Path(__file__).parent
guide = (root/'SKILL.md').read_text(encoding='utf8')
errors = (root/'references/error-map.md').read_text(encoding='utf8')


class Runbook(unittest.TestCase):
    def test_safety_first(self):
        self.assertLess(guide.index('Protect the device'), guide.index('Follow the error'))
        self.assertIn('Do not revoke', guide)
        self.assertIn('approval', guide)
        self.assertIn('untrusted', guide)

    def test_error_table(self):
        rows = [line for line in errors.splitlines() if line.startswith('|')][2:]
        self.assertEqual(len(rows), 11)
        for row in rows:
            self.assertEqual(len(row.strip('|').split('|')), 4)
        for word in ('DeviceEndpointNotInitialized','TCP port poll failed','-80045','invalid or missing'):
            self.assertIn(word, errors)
            self.assertIn(word, guide)

    def test_no_fixed_route(self):
        self.assertNotRegex(errors+guide, r'\b(?:\d{1,3}\.){3}\d{1,3}\b')

    def test_explicit_use(self):
        self.assertIn('allow_implicit_invocation: false', (root/'agents/openai.yaml').read_text(encoding='utf8'))

    def test_relative_links(self):
        for name in ('README.md','SKILL.md','references/error-map.md'):
            page = root/name
            for link in re.findall(r'\]\(([^)]+)\)', page.read_text(encoding='utf8')):
                if not link.startswith('https://'):
                    self.assertTrue((page.parent/link).is_file(),link)
