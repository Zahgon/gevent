from __future__ import absolute_import
from __future__ import division
from __future__ import print_function

from collections import defaultdict

try:
    import selectors as __selectors__
except ImportError:
    import selectors2 as __selectors__
    __target__ = 'selectors2'

from gevent.hub import _get_hub_noargs as get_hub
from gevent import sleep
from gevent._compat import iteritems
from gevent._compat import itervalues
from gevent._util import copy_globals
from gevent._util import Lazy

from gevent.event import Event
from gevent.select import _EV_READ
from gevent.select import _EV_WRITE

__implements__ = [
    'DefaultSelector',
]
__extra__ = [
    'GeventSelector',
]
__all__ = __implements__ + __extra__

__imports__ = copy_globals(
    __selectors__, globals(),
    names_to_ignore=__all__,
    dunder_names_to_keep=('__all__',)
)

_POLL_ALL = _EV_READ | _EV_WRITE

EVENT_READ = __selectors__.EVENT_READ
EVENT_WRITE = __selectors__.EVENT_WRITE
_ALL_EVENTS = EVENT_READ | EVENT_WRITE
SelectorKey = __selectors__.SelectorKey

_BaseSelectorImpl = getattr(
    __selectors__,
    '_BaseSelectorImpl',
    __selectors__.BaseSelector
)

class GeventSelector(_BaseSelectorImpl):


    def __init__(self, hub=None):
        if hub is not None:
            self.hub = hub
        self._active_watchers = {}
        self._inactive_watchers = {}
        self._accumulated_events = defaultdict(int)
        self._ready = Event()
        super(GeventSelector, self).__init__()

    if not hasattr(_BaseSelectorImpl, '_key_from_fd'):
        def _key_from_fd(self, fd):
            try:
                return self._fd_to_key[fd]
            except KeyError:
                return None




    def register(self, fileobj, events, data=None):
        """
        Register a file object for selection, monitoring it for I/O events.

        *fileobj* is the file object to monitor. It may either be an integer file descriptor
        or an object with a ``fileno()`` method. *events* is a bitwise mask of events to
        monitor. *data* is an opaque object.

        :return: A new `SelectorKey` instance.
        :raises ValueError: In case of invalid
            event mask or file descriptor
        :raises KeyError: if the file object is already registered.

        .. versionchanged:: 25.8.1
           More reliably raises a ``ValueError`` if the file descriptor
           is invalid.
        """
        key = _BaseSelectorImpl.register(self, fileobj, events, data)

        if events == _ALL_EVENTS:
            flags = _POLL_ALL
        elif events == EVENT_READ:
            flags = _EV_READ
        else:
            flags = _EV_WRITE


        loop = self.hub.loop
        io = loop.io
        MAXPRI = loop.MAXPRI

        try:
            self._inactive_watchers[key.fd] = watcher = io(key.fd, flags)
        except OSError as e:
            raise ValueError('Invalid file descriptor') from e
        watcher.priority = MAXPRI
        return key

    def unregister(self, fileobj):
        key = _BaseSelectorImpl.unregister(self, fileobj)
        if key.fd in self._active_watchers:
            watcher = self._active_watchers.pop(key.fd)
        else:
            watcher = self._inactive_watchers.pop(key.fd)
        watcher.stop()
        watcher.close()
        self._accumulated_events.pop(key.fd, None)
        return key


    def select(self, timeout=None):
        """
        Poll for I/O.

        Note that, like the built-in selectors, this will block
        indefinitely if no timeout is given and no files have been
        registered.
        """

        if timeout is not None and timeout < 0:
            timeout = 0

        for fd, watcher in iteritems(self._inactive_watchers):
            watcher.start(self.__callback, fd, pass_events=True)
        self._active_watchers.update(self._inactive_watchers)
        self._inactive_watchers.clear()

        if self._ready.is_set():
            sleep()
        self._ready.wait(timeout)
        self._ready.clear()

        result = []
        for fd, event in iteritems(self._accumulated_events):
            key = self._key_from_fd(fd)
            watcher = self._active_watchers.pop(fd)

            watcher.stop()
            if key:
                result.append((key, event & key.events))
                self._inactive_watchers[fd] = watcher
            else: # pragma: no cover
                watcher.close()

        self._accumulated_events.clear()
        return result

    def close(self):
        for d in self._active_watchers, self._inactive_watchers:
            if d is None:
                continue # already closed
            for watcher in itervalues(d):
                watcher.stop()
                watcher.close()
        self._active_watchers = self._inactive_watchers = None
        self._accumulated_events = None
        self.hub = None
        _BaseSelectorImpl.close(self)


DefaultSelector = GeventSelector

