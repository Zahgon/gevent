# -*- coding: utf-8 -*-

from __future__ import print_function, absolute_import, division


import sys
import os


PY311 = sys.version_info[:2] >= (3, 11)
PY312 = sys.version_info[:2] >= (3, 12)
PY313 = sys.version_info[:2] >= (3, 13)
PY314 = sys.version_info[:2] >= (3, 14)
PYPY = hasattr(sys, 'pypy_version_info')
WIN = sys.platform.startswith("win")
LINUX = sys.platform.startswith('linux')
OSX = MAC = sys.platform == 'darwin'


GLOBAL_PURE_PYTHON = bool(PYPY or os.environ.get('PURE_PYTHON'))
_GEVENT_PURE_PYTHON = os.environ.get('GEVENT_PURE_PYTHON')
if _GEVENT_PURE_PYTHON and 'gevent.' not in _GEVENT_PURE_PYTHON:
    GLOBAL_PURE_PYTHON = True

PURE_PYTHON = GLOBAL_PURE_PYTHON

def pure_python_module(mod_name):
    if GLOBAL_PURE_PYTHON:
        pure = True
    elif not _GEVENT_PURE_PYTHON:
        pure = False
    else:
        pure = mod_name in _GEVENT_PURE_PYTHON.split(',')
    return pure




string_types = (str,)
integer_types = (int,)
text_type = str
native_path_types = (str, bytes)
thread_mod_name = '_thread'

hostname_types = tuple(set(string_types + (bytearray, bytes)))

def NativeStrIO():
    import io
    return io.BytesIO() if str is bytes else io.StringIO()


from abc import ABC # pylint:disable=unused-import



def reraise(t, value, tb=None): # pylint:disable=unused-argument
    if value.__traceback__ is not tb and tb is not None:
        raise value.with_traceback(tb)
    raise value
def exc_clear():
    pass



try:
    import _imp as imp
except ImportError:
    import imp # pylint:disable=deprecated-module
imp_acquire_lock = imp.acquire_lock
imp_release_lock = imp.release_lock

iteritems = dict.items
itervalues = dict.values
xrange = range
izip = zip


from os import PathLike # pylint:disable=unused-import
from os import fspath
_fspath = fspath
from os import fsencode # pylint:disable=unused-import
from os import fsdecode # pylint:disable=unused-import

from time import perf_counter
from time import get_clock_info
from time import monotonic
perf_counter = perf_counter
monotonic = monotonic
get_clock_info = get_clock_info


def get_this_psutil_process():
    try:
        from psutil import Process, AccessDenied
        try:
            proc = Process()
            proc.memory_full_info()
        except AccessDenied: # pragma: no cover
            proc = None
    except ImportError:
        proc = None
    return proc
