# -*- coding: utf-8 -*-
import sys

from gevent.exceptions import LoopExit

from ._state import is_object_patched
from ._util import _notify_patch
from ._util import _patch_module
from ._util import _queue_warning





class BasePatcher:


    gevent_threading_mod = None
    gevent_thread_mod = None

    thread_mod = None
    threading_mod = None
    orig_current_thread = None
    main_thread = None
    orig_shutdown = None

    def __init__(self, threading=True, _threading_local=True, Event=True, logging=True,
                 existing_locks=True,
                 _warnings=None):
        self.threading = threading
        self.threading_local = _threading_local
        self.Event = Event
        self.logging = logging
        self.existing_locks = existing_locks
        self.warnings = _warnings



    def __call__(self):


        self.threading_mod = __import__('threading')
        self.orig_current_thread = self.threading_mod.current_thread()
        self.main_thread = self.threading_mod.main_thread()
        self.orig_shutdown = self.threading_mod._shutdown

        gevent_thread_mod, thread_mod = _patch_module('thread',
                                                      _warnings=self.warnings,
                                                      _notify_did_subscribers=False)


        if self.threading:
            self.patch_threading_event_logging_existing_locks()

        if self.threading_local:
            self.patch__threading_local()

        if self.threading:
            self.patch_active_threads()


        already_patched = is_object_patched('threading', '_shutdown')

        if self.orig_current_thread == self.threading_mod.main_thread() and not already_patched:
            self.patch_threading_shutdown_on_main_thread_not_already_patched()
            self.patch_main_thread_cleanup()

        elif not already_patched:
            self.patch_shutdown_not_on_main_thread()

        from gevent import events
        _notify_patch(events.GeventDidPatchModuleEvent('thread',
                                                       gevent_thread_mod,
                                                       thread_mod))
        if self.gevent_threading_mod is not None:
            _notify_patch(events.GeventDidPatchModuleEvent('threading',
                                                           self.gevent_threading_mod,
                                                           self.threading_mod))





    def patch_active_threads(self):
        raise NotImplementedError

    def patch_threading_shutdown_on_main_thread_not_already_patched(self):
        raise NotImplementedError



