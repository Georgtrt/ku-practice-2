"""Configuration validation tests."""
import unittest
from pathlib import Path
from src.config import validate, load_config


class ConfigTests(unittest.TestCase):
    """Exercise all six settings."""

    def setUp(self):
        self.data = dict(package='A', repository='graph.yaml',
                         test_mode=True, version='1.0',
                         ascii_tree=False, filter='')

    def test_valid(self):
        self.assertEqual(validate(self.data).package, 'A')

    def test_invalid_fields(self):
        invalid = dict(package='a b', repository='', test_mode='true',
                       version='', ascii_tree=1, filter=None)
        for key, value in invalid.items():
            with self.subTest(key=key):
                with self.assertRaises(ValueError):
                    validate(dict(self.data, **{key: value}))

    def test_missing_and_unknown(self):
        with self.assertRaises(ValueError):
            validate({})
        with self.assertRaises(ValueError):
            validate(dict(self.data, other=1))

    def test_invalid_url(self):
        with self.assertRaises(ValueError):
            validate(dict(self.data, test_mode=False))

    def test_local_file(self):
        config = load_config('config.yaml')
        self.assertTrue(Path(config.repository).is_file())

    def test_missing_repository(self):
        from tempfile import TemporaryDirectory
        import yaml
        with TemporaryDirectory() as folder:
            path = Path(folder) / 'config.yaml'
            path.write_text(yaml.safe_dump(self.data), encoding='utf-8')
            with self.assertRaisesRegex(ValueError, 'file not found'):
                load_config(path)
