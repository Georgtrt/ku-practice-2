"""Lightweight comparison of common APK version forms."""
import re
import operator

TOKEN = re.compile(r'\d+|[A-Za-z]+')
DEPENDENCY = re.compile(r'^([^<>=~!]+)([<>=~]*)(.*)$')
SUFFIX = {'alpha': -5, 'beta': -4, 'pre': -3, 'rc': -2,
          'cvs': 1, 'svn': 2, 'git': 3, 'hg': 4, 'p': 5}
OPS = {'=': operator.eq, '>': operator.gt, '<': operator.lt,
       '>=': operator.ge, '<=': operator.le, '><': operator.ne}


def tokens(value):
    """Split numeric and alphabetic components for natural sorting."""
    return tuple((1, int(x)) if x.isdigit() else (0, x)
                 for x in TOKEN.findall(value))


def version_key(value):
    """Compare common numeric releases, prereleases and revisions."""
    core, _, revision = value.partition('-r')
    base, _, suffix = core.partition('_')
    match = re.match(r'([a-z]+)(\d*)', suffix)
    rank = SUFFIX.get(match[1], 0) if match else 0
    number = int(match[2] or '0') if match else 0
    return tokens(base), rank, number, int(revision or '0')


def split_requirement(value):
    """Split an APK dependency into name, comparison and version."""
    match = DEPENDENCY.fullmatch(value)
    if match is None:
        raise ValueError(f'Unsupported dependency: {value}')
    return match.groups()


def matches(actual, op, expected):
    """Check a common APK version condition; unknown versions fail."""
    if not op:
        return True
    if not actual:
        return False
    if op in ('~', '=~'):
        return (actual == expected or any(actual.startswith(expected + sep)
                                          for sep in ('.', '-', '_')))
    if op not in OPS:
        return False
    if op == '=':
        return actual == expected
    return OPS[op](version_key(actual), version_key(expected))
