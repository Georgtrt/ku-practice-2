"""Read the APK v2 repository index, without invoking apk."""
from dataclasses import dataclass
from io import BytesIO
from urllib.request import urlopen
import tarfile


@dataclass(frozen=True)
class Package:
    """The fields relevant to dependency analysis."""

    name: str
    version: str
    dependencies: tuple = ()
    provides: tuple = ()
    priority: int = 0

    @property
    def label(self):
        """Unambiguous name and version."""
        return f'{self.name}={self.version}'


def parse_index(text):
    """Parse blank-line-separated APKINDEX records (P, V, D, p, k)."""
    packages = {}
    for block in text.replace('\r\n', '\n').strip().split('\n\n'):
        fields = dict(line.split(':', 1) for line in block.splitlines()
                      if ':' in line)
        if 'P' not in fields or 'V' not in fields:
            continue
        package = Package(fields['P'], fields['V'],
                          tuple(fields.get('D', '').split()),
                          tuple(fields.get('p', '').split()),
                          int(fields.get('k', '0')))
        packages[package.label] = package
    if not packages:
        raise ValueError('APKINDEX: no package records')
    return packages


def unpack_index(raw):
    """Read only APKINDEX from a tar.gz, including signed archives."""
    with tarfile.open(fileobj=BytesIO(raw), mode='r:gz',
                      ignore_zeros=True) as archive:
        for member in archive:
            if member.name.removeprefix('./') == 'APKINDEX':
                file = archive.extractfile(member)
                if file is not None:
                    return file.read().decode('utf-8')
    raise ValueError('Archive does not contain APKINDEX')


def fetch_index(url):
    """Download index from an architecture directory or archive URL."""
    if not url.endswith('APKINDEX.tar.gz'):
        url = url.rstrip('/') + '/APKINDEX.tar.gz'
    with urlopen(url, timeout=30) as response:
        return parse_index(unpack_index(response.read()))


def select_package(packages, name, version):
    """Require the requested version; never silently use the latest."""
    key = f'{name}={version}'
    if key not in packages:
        raise ValueError(f'Package/version not in index: {key}')
    return packages[key]
