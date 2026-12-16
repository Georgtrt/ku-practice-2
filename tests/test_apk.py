"""Tests for real-format index decoding and exact version selection."""
from io import BytesIO
import tarfile
import unittest
from unittest.mock import patch

from src.apk import fetch_index, parse_index, select_package, unpack_index

INDEX = 'P:a\nV:1-r0\nD:b>=1 so:x\n\nP:b\nV:1-r0\np:so:x\n'


def archive_bytes(text=INDEX):
    """Create an in-memory archive for tests, not in the repository."""
    output = BytesIO()
    with tarfile.open(fileobj=output, mode='w:gz') as archive:
        payload = text.encode()
        member = tarfile.TarInfo('APKINDEX')
        member.size = len(payload)
        archive.addfile(member, BytesIO(payload))
    return output.getvalue()


class ApkTests(unittest.TestCase):
    """Verify download plumbing and raw fields independently."""

    def test_parse(self):
        packages = parse_index(INDEX)
        self.assertEqual(packages['a=1-r0'].dependencies,
                         ('b>=1', 'so:x'))
        self.assertEqual(packages['b=1-r0'].provides, ('so:x',))

    def test_version(self):
        packages = parse_index(INDEX)
        self.assertEqual(select_package(packages, 'a', '1-r0').name, 'a')
        with self.assertRaises(ValueError):
            select_package(packages, 'a', '2-r0')

    def test_archive(self):
        self.assertEqual(unpack_index(archive_bytes()), INDEX)

    def test_fetch(self):
        with patch('src.apk.urlopen', return_value=BytesIO(
                archive_bytes())) as mock:
            self.assertIn('a=1-r0', fetch_index('https://example.org/x86'))
            mock.assert_called_once_with(
                'https://example.org/x86/APKINDEX.tar.gz', timeout=30)

    def test_empty(self):
        with self.assertRaises(ValueError):
            parse_index('')

    def test_signed_style_archive(self):
        output = BytesIO()
        with tarfile.open(fileobj=output, mode='w:gz') as archive:
            signature = b'signature fixture'
            member = tarfile.TarInfo('.SIGN.RSA.test')
            member.size = len(signature)
            archive.addfile(member, BytesIO(signature))
        raw = output.getvalue() + archive_bytes()
        self.assertEqual(unpack_index(raw), INDEX)
