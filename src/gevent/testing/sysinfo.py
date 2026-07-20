import errno
import os
import sys

import gevent.core
from gevent import _compat as gsysinfo

VERBOSE = sys.argv.count('-v') > 1

PYPY = gsysinfo.PYPY
CPYTHON = not PYPY

WIN = gsysinfo.WIN
LINUX = gsysinfo.LINUX
OSX = gsysinfo.OSX

PURE_PYTHON = gsysinfo.PURE_PYTHON

get_this_psutil_process = gsysinfo.get_this_psutil_process

LIBUV = 'libuv' in gevent.core.loop.__module__ # pylint:disable=no-member
CFFI_BACKEND = PYPY or LIBUV or 'cffi' in os.getenv('GEVENT_LOOP', '')

if '--debug-greentest' in sys.argv:
    sys.argv.remove('--debug-greentest')
    DEBUG = True
else:
    DEBUG = False

RUN_LEAKCHECKS = os.getenv('GEVENTTEST_LEAKCHECK')
RUN_COVERAGE = os.getenv("COVERAGE_PROCESS_START") or os.getenv("GEVENTTEST_COVERAGE")

PLATFORM_SPECIFIC_SUFFIXES = ('2', '279', '3')
if WIN:
    PLATFORM_SPECIFIC_SUFFIXES += ('posix',)


PY310_EXACTLY = None
PY311 = None
PY312 = None
PY313 = None
PY314 = None
PY315 = None

NON_APPLICABLE_SUFFIXES = ()
if sys.version_info[0] == 3:
    NON_APPLICABLE_SUFFIXES += ('2', '279')
    PY3 = True
    if sys.version_info[1] >= 10:
        if sys.version_info[:2] == (3, 10):
            PY310_EXACTLY = True
    if sys.version_info[1] >= 11:
        PY311 = True
    if sys.version_info[1] >= 12:
        PY312 = True
    if sys.version_info[1] >= 13:
        PY313 = True
    if sys.version_info[1] >= 14:
        PY314 = True
    if sys.version_info[1] >= 15:
        PY315 = True

else: # pragma: no cover
    raise ImportError('Unsupported major python version')

PYPY3 = PYPY and PY3

if WIN:
    NON_APPLICABLE_SUFFIXES += ("posix",)
    NON_APPLICABLE_SUFFIXES += ("fileobject2",)
    SHARED_OBJECT_EXTENSION = ".pyd"
else:
    SHARED_OBJECT_EXTENSION = ".so"

RUNNING_ON_GITHUB_ACTIONS = os.environ.get('GITHUB_ACTIONS')
RUNNING_ON_TRAVIS = os.environ.get('TRAVIS') or RUNNING_ON_GITHUB_ACTIONS
RUNNING_ON_APPVEYOR = os.environ.get('APPVEYOR')
RUNNING_ON_CI = RUNNING_ON_TRAVIS or RUNNING_ON_APPVEYOR
RUNNING_ON_GITHUB_ACTIONS_WINDOWS = RUNNING_ON_GITHUB_ACTIONS and WIN
RUNNING_ON_MANYLINUX = os.environ.get('GEVENT_MANYLINUX')
RUNNING_ON_MUSLLINUX = 'musllinux' in os.environ.get('GEVENT_MANYLINUX_NAME', '')

if RUNNING_ON_APPVEYOR:
    NON_APPLICABLE_SUFFIXES += ('corecext',)

EXPECT_POOR_TIMER_RESOLUTION = (
    PYPY3
    or WIN
    or (LIBUV and PYPY)
    or RUN_COVERAGE
    or (OSX and RUNNING_ON_CI)
)


CONN_ABORTED_ERRORS = []
def _make_socket_errnos(*names):
    result = []
    for name in names:
        try:
            x = getattr(errno, name)
        except AttributeError:
            pass
        else:
            result.append(x)
    return frozenset(result)

CONN_ABORTED_ERRORS = _make_socket_errnos('WSAECONNABORTED', 'ECONNRESET')
CONN_REFUSED_ERRORS = _make_socket_errnos('WSAECONNREFUSED', 'ECONNREFUSED')

RESOLVER_ARES = os.getenv('GEVENT_RESOLVER') == 'ares'
RESOLVER_DNSPYTHON = os.getenv('GEVENT_RESOLVER') == 'dnspython'

RESOLVER_NOT_SYSTEM = RESOLVER_ARES or RESOLVER_DNSPYTHON

def get_python_version():
    """
    Return a string of the simple python version,
    such as '3.8.0b4'. Handles alpha, beta, release candidate, and final releases.
    """
    version = '%s.%s.%s' % sys.version_info[:3]
    if sys.version_info[3] == 'alpha':
        version += 'a%s' % sys.version_info[4]
    elif sys.version_info[3] == 'beta':
        version += 'b%s' % sys.version_info[4]
    elif sys.version_info[3] == 'candidate':
        version += 'rc%s' % sys.version_info[4]

    return version


def _check_linux_version_at_least(major, minor, error_kind):
    from platform import system
    if system() != 'Linux':
        return  False

    from platform import release as _release
    release = _release()
    try:
        ver_strings = (release or '0').split('.', 2)

        if not ver_strings or int(ver_strings[0]) < major: # no way.
            return False

        if int(ver_strings[0]) > major: # Way newer!
            return True

        assert major == int(ver_strings[0]) # Exactly the major

        if len(ver_strings) < 2: # no minor version, assume no
            return False

        if int(ver_strings[1]) < minor:
            return False

        assert int(ver_strings[1]) >= minor, (ver_strings[1], minor)
        return True
    except AssertionError:
        raise
    except Exception: # pylint:disable=broad-exception-caught
        import warnings
        warnings.warn('Unable to parse version %r; assuming no %s support' % (
            release, error_kind
        ))
        return False



def libev_supports_linux_iouring():
    return _check_linux_version_at_least(5, 3, 'iouring')


def resolver_dnspython_available():
    from importlib import metadata
    try:
        metadata.distribution('dnspython')
    except metadata.PackageNotFoundError:
        return False
    return True
