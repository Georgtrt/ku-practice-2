"""End-to-end tests, using offline metadata and temporary output."""
from contextlib import redirect_stdout, redirect_stderr
from io import StringIO
import unittest
from src.main import main


class CliTests(unittest.TestCase):
    """Run actual CLI code without external network access."""

    def run_cli(self, args):
        output = StringIO()
        with redirect_stdout(output), redirect_stderr(output):
            code = main(args)
        return code, output.getvalue()

    def test_all_stages(self):
        for stage, expected in enumerate(('package:', 'Direct dependencies:',
                                          'BFS:', 'Reverse dependencies:',
                                          'flowchart TD'), 1):
            with self.subTest(stage=stage):
                code, text = self.run_cli(['--stage', str(stage)])
                self.assertEqual(code, 0)
                self.assertIn(expected, text)

    def test_real_metadata(self):
        for name in ('musl', 'zlib', 'xz-libs'):
            args = [f'examples/{name}.yaml', '--offline-index',
                    'examples/alpine_snapshot.txt']
            code, text = self.run_cli(args)
            self.assertEqual(code, 0)
            self.assertIn(f'{name}=', text)
            self.assertIn('musl=1.2.5-r13', text)
            self.assertEqual(text.count(' --> '), int(name != 'musl'))

    def test_bad_path(self):
        code, text = self.run_cli(['missing.yaml'])
        self.assertEqual(code, 1)
        self.assertIn('Error:', text)

    def test_real_direct(self):
        code, text = self.run_cli(['examples/zlib.yaml', '--stage', '2',
                                   '--offline-index',
                                   'examples/alpine_snapshot.txt'])
        self.assertEqual(code, 0)
        self.assertIn('Direct dependencies: so:libc.musl-x86_64.so.1', text)
