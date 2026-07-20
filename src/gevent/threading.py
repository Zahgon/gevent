

import os
import sys

PY313 = sys.version_info[:2] >= (3, 13)

__implements__ = [
    'local',
    '_allocate_lock',
    'Lock',
    '_get_ident',
    '_sleep',
    '_DummyThread',
] + ([
    '_start_new_thread',
] if not PY313 else [
    '_start_joinable_thread',
    '_ThreadHandle',
    '_make_thread_handle',
])


__extensions__ = [
]


import threading as __threading__ # imports os, sys, _thread, functools, time, itertools
_DummyThread_ = __threading__._DummyThread
_MainThread_ = __threading__._MainThread


from gevent.local import local
from gevent.thread import start_new_thread as _start_new_thread
from gevent.thread import start_joinable_thread
from gevent.thread import _ThreadHandle
from gevent.thread import _make_thread_handle
from gevent.thread import allocate_lock as _allocate_lock
from gevent.thread import get_ident as _get_ident
from gevent.hub import sleep as _sleep, getcurrent
from gevent.lock import RLock


from gevent._util import LazyOnClass

local = local
start_new_thread = _start_new_thread
_start_joinable_thread = start_joinable_thread
_make_thread_handle = _make_thread_handle
_ThreadHandle = _ThreadHandle
allocate_lock = _allocate_lock
_get_ident = _get_ident
_sleep = _sleep
getcurrent = getcurrent

Lock = _allocate_lock
RLock = RLock



def _make_cleanup_id(gid):
    return _

_weakref = None


class _DummyThread(_DummyThread_):




    _Thread__stopped = _is_stopped = _stopped = False
    _Thread__initialized = _initialized = True
    _Thread__daemonic = _daemonic = True
    _Thread__args = _args = ()
    _Thread__kwargs = _kwargs = None
    _Thread__target = _target = None
    _Thread_ident = _ident = None
    _Thread__started = _started = __threading__.Event()
    _Thread__started.set()
    _tstate_lock = None


    def __init__(self): # pylint:disable=super-init-not-called

        self._name = self._Thread__name = __threading__._newname("Dummy-%d")
        self._set_ident()
        self.__ghandle = _make_thread_handle(self._ident)
        try:
            self._native_id = __threading__.get_native_id()
        except AttributeError: # pragma: no cover
            pass

        g = getcurrent()
        gid = _get_ident(g)
        __threading__._active[gid] = self
        rawlink = getattr(g, 'rawlink', None)
        if rawlink is not None:
            rawlink(_cleanup)
        else:
            ref = self.__weakref_ref
            ref = ref(g, _make_cleanup_id(gid)) # pylint:disable=too-many-function-args
            self.__raw_ref = ref
            assert self.__raw_ref is ref # prevent pylint thinking its unused


    __ghandle_prop = property(
        lambda self: self.__ghandle,
        lambda self, new_value: setattr(self, '_DummyThread__ghandle', new_value),
        lambda self: delattr(self, '_DummyThread__ghandle')
    )

    if hasattr(__threading__.main_thread(), '_handle'):
        _handle = __ghandle_prop
        _G_HANDLE_NAME = '_handle'
    elif hasattr(__threading__.main_thread(), '_os_thread_handle'):
        _os_thread_handle = __ghandle_prop
        _G_HANDLE_NAME = '_os_thread_handle'
    else:
        assert not PY313
        _G_HANDLE_NAME = None
    del __ghandle_prop

    def _Thread__stop(self):
        pass

    _stop = _Thread__stop # py3

    def _wait_for_tstate_lock(self, *args, **kwargs): # pylint:disable=signature-differs
        pass



    _NEEDS_CLASS_FORK_FIXUP = (
        (sys.version_info[:2] == (3, 11) and sys.version_info[:3] >= (3, 11, 8))
        or sys.version_info[:3] >= (3, 12, 2)
    )

    if _NEEDS_CLASS_FORK_FIXUP:
        @property
        def __class__(self):
            return type(self)

        @__class__.setter
        def __class__(self, new_class):
            if new_class is not _MainThread_:
                object.__dict__['__class__'].__set__(self, new_class)









class Thread(__threading__.Thread):
    pass



__implements__.append('Thread')

class Timer(Thread, __threading__.Timer): # pylint:disable=abstract-method,inherit-non-class
    pass

__implements__.append('Timer')

_set_sentinel = allocate_lock
if sys.version_info[:2] < (3, 13):
    __implements__.append('_set_sentinel')
else:
    __extensions__.append('_set_sentinel')

__implements__.remove('_get_ident')
__implements__.append('get_ident')
get_ident = _get_ident
__implements__.remove('_sleep')

if hasattr(__threading__, '_CRLock'):

    _CRLock = None
    __implements__.append('_CRLock')


class _ForkHooks:

    _before_fork_current_thread = None
    _before_fork_active = None
    _before_fork_ident = None





_fork_hooks = _ForkHooks()

