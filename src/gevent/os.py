
from __future__ import absolute_import

import os
from stat import S_ISREG

from gevent.hub import _get_hub_noargs as get_hub
from gevent.hub import reinit
from gevent.event import Event
from gevent._config import config
from gevent._util import copy_globals
import errno

EAGAIN = getattr(errno, 'EAGAIN', 11)

try:
    import fcntl
except ImportError:
    fcntl = None

__implements__ = ['fork',]
__extensions__ = ['tp_read', 'tp_write']

_read = os.read
_write = os.write
_close = os.close
_fstat = os.fstat


ignored_errors = [EAGAIN, errno.EINTR]


_NO_DEFER_REG_FILE = True

if fcntl:
    def _check_fd_valid(fd):
        return fcntl.fcntl(fd, fcntl.F_GETFD)
else:
    def _check_fd_valid(fd): # pylint: disable=unused-argument
        pass

if fcntl:
    _closing_fd_to_event = {}
    __implements__ += ['close',]

    def close(fd):
        """
        Close a file descriptor.

        This function cooperates with gevent to avoid crashing
        the process if you (accidentally) call it while you're
        still performing IO on the file descriptor; for example, if you have it
        registered with a ``Selector`` implementation, which documents
        that you *must* unregister FDs before closing them.

        If the *fd* refers to a regular file, this cooperation is *not*
        used. This is because trying to use gevent to poll on regular
        files doesn't work and shouldn't be done. We assume that everyone
        is following the rules.

        .. caution::
           This function is not intended for use on Windows.

        .. versionadded:: 25.8.1
        """

        _check_fd_valid(fd)
        stats = _fstat(fd)
        if S_ISREG(stats.st_mode) and _NO_DEFER_REG_FILE:
            return _close(fd)

        hub = get_hub()
        loop = hub.loop

        if fd in _closing_fd_to_event:
            event = _closing_fd_to_event.pop(fd, None)
            if event is not None:
                with loop.idle() as watcher:
                    hub.wait(watcher)

                event.wait(0.001) # arbitrary amount of time

            raise OSError(errno.EBADF)


        loop.closing_fd(fd)
        check = loop.check()
        event = Event()
        _closing_fd_to_event[fd] = event
        def cb(fd):
            try:
                _close(fd)
            except OSError:
                pass
            finally:
                event.set()
                _closing_fd_to_event.pop(fd, None)
                check.stop()
                check.close()
        check.start(cb, fd)


    __extensions__ += ['make_nonblocking', 'nb_read', 'nb_write',]

    def make_nonblocking(fd):
        """Put the file descriptor *fd* into non-blocking mode if
        possible.

        :return: A boolean value that evaluates to True if successful.
        """
        flags = fcntl.fcntl(fd, fcntl.F_GETFL, 0)
        if not bool(flags & os.O_NONBLOCK):
            fcntl.fcntl(fd, fcntl.F_SETFL, flags | os.O_NONBLOCK)
            return True

    def nb_read(fd, n):
        """
        Read up to *n* bytes from file descriptor *fd*. Return a
        byte string containing the bytes read, which may be shorter than
        *n*. If end-of-file is reached, an empty string is returned.

        The descriptor must be in non-blocking mode.
        """
        hub = None
        event = None
        try:
            while 1:
                try:
                    result = _read(fd, n)
                    return result
                except OSError as e:
                    if e.errno not in ignored_errors:
                        raise
                if hub is None:
                    hub = get_hub()
                    event = hub.loop.io(fd, 1)
                hub.wait(event)
        finally:
            if event is not None:
                event.close()
                event = None
                hub = None


    def nb_write(fd, buf):
        """
        Write some number of bytes from buffer *buf* to file
        descriptor *fd*. Return the number of bytes written, which may
        be less than the length of *buf*.

        The file descriptor must be in non-blocking mode.
        """
        hub = None
        event = None
        try:
            while 1:
                try:
                    result = _write(fd, buf)
                    return result
                except OSError as e:
                    if e.errno not in ignored_errors:
                        raise
                if hub is None:
                    hub = get_hub()
                    event = hub.loop.io(fd, 2)
                hub.wait(event)
        finally:
            if event is not None:
                event.close()
                event = None
                hub = None


def tp_read(fd, n):
    pass


def tp_write(fd, buf):
    pass


if hasattr(os, 'fork'):

    _raw_fork = os.fork

    def fork_gevent():
        """
        Forks the process using :func:`os.fork` and prepares the
        child process to continue using gevent before returning.

        .. note::

            The PID returned by this function may not be waitable with
            either the original :func:`os.waitpid` or this module's
            :func:`waitpid` and it may not generate SIGCHLD signals if
            libev child watchers are or ever have been in use. For
            example, the :mod:`gevent.subprocess` module uses libev
            child watchers (which parts of gevent use libev child
            watchers is subject to change at any time). Most
            applications should use :func:`fork_and_watch`, which is
            monkey-patched as the default replacement for
            :func:`os.fork` and implements the ``fork`` function of
            this module by default, unless the environment variable
            ``GEVENT_NOWAITPID`` is defined before this module is
            imported.

        .. versionadded:: 1.1b2
        """
        import warnings
        with warnings.catch_warnings():
            warnings.simplefilter('ignore', DeprecationWarning)
            result = _raw_fork()
        if not result:
            reinit()
        return result

    def fork():
        """
        A wrapper for :func:`fork_gevent` for non-POSIX platforms.
        """
        return fork_gevent()

    if hasattr(os, 'forkpty'):
        _raw_forkpty = os.forkpty

        def forkpty_gevent():
            pass

        forkpty = forkpty_gevent

        __implements__.append('forkpty')
        __extensions__.append("forkpty_gevent")

    if hasattr(os, 'WNOWAIT') or hasattr(os, 'WNOHANG'):
        import time

        _waitpid = os.waitpid
        _WNOHANG = os.WNOHANG

        _on_child_hook = lambda: None

        _watched_children = {}



        def waitpid(pid, options):
            """
            Wait for a child process to finish.

            If the child process was spawned using
            :func:`fork_and_watch`, then this function behaves
            cooperatively. If not, it *may* have race conditions; see
            :func:`fork_gevent` for more information.

            The arguments are as for the underlying
            :func:`os.waitpid`. Some combinations of *options* may not
            be supported cooperatively (as of 1.1 that includes
            WUNTRACED). Using a *pid* of 0 to request waiting on only processes
            from the current process group is not cooperative. A *pid* of -1
            to wait for any child is non-blocking, but may or may not
            require a trip around the event loop, depending on whether any children
            have already terminated but not been waited on.

            Availability: POSIX.

            .. versionadded:: 1.1b1
            .. versionchanged:: 1.2a1
               More cases are handled in a cooperative manner.
            """


            if pid <= 0:
                if pid == -1:
                    finished_at = None
                    for k, v in _watched_children.items():
                        if (
                                isinstance(v, tuple)
                                and (finished_at is None or v[2] < finished_at)
                        ):
                            pid = k
                            finished_at = v[2]

                if pid <= 0:
                    if pid == -1 and options == 0:
                        hub = get_hub()
                        with hub.loop.child(0, False) as watcher:
                            hub.wait(watcher)
                            return watcher.rpid, watcher.rstatus
                    return _waitpid(pid, options)

            if pid in _watched_children:

                if options & _WNOHANG or isinstance(_watched_children[pid], tuple):
                    result = _watched_children[pid]
                    if isinstance(result, tuple):
                        del _watched_children[pid]
                        return result[:2]
                    return (0, 0)

                watcher = _watched_children[pid]
                with watcher.loop.child(pid, False) as new_watcher:
                    get_hub().wait(new_watcher)
                return watcher.rpid, watcher.rstatus

            return _waitpid(pid, options)

        def _watch_child(pid, callback=None, loop=None, ref=False):
            loop = loop or get_hub().loop
            watcher = loop.child(pid, ref=ref)
            _watched_children[pid] = watcher
            watcher.start(_on_child, watcher, callback)

        def fork_and_watch(callback=None, loop=None, ref=False, fork=fork_gevent):
            """
            Fork a child process and start a child watcher for it in the parent process.

            This call cooperates with :func:`waitpid` to enable cooperatively waiting
            for children to finish. When monkey-patching, these functions are patched in as
            :func:`os.fork` and :func:`os.waitpid`, respectively.

            In the child process, this function calls :func:`gevent.hub.reinit` before returning.

            Availability: POSIX.

            :keyword callback: If given, a callable that will be called with the child watcher
                when the child finishes.
            :keyword loop: The loop to start the watcher in. Defaults to the
                loop of the current hub.
            :keyword fork: The fork function. Defaults to :func:`the one defined in this
                module <gevent.os.fork_gevent>` (which automatically calls :func:`gevent.hub.reinit`).
                Pass the builtin :func:`os.fork` function if you do not need to
                initialize gevent in the child process.

            .. versionadded:: 1.1b1
            .. seealso::
                :func:`gevent.monkey.get_original` To access the builtin :func:`os.fork`.
            """
            pid = fork()
            if pid:
                _watch_child(pid, callback, loop, ref)
            return pid

        __extensions__.append('fork_and_watch')
        __extensions__.append('fork_gevent')

        if 'forkpty' in __implements__:
            def forkpty_and_watch(callback=None, loop=None, ref=False, forkpty=forkpty_gevent):
                pass

            __extensions__.append('forkpty_and_watch')

        if not config.disable_watch_children:
            def fork(*args, **kwargs):
                """
                Forks a child process and starts a child watcher for it in the
                parent process so that ``waitpid`` and SIGCHLD work as expected.

                This implementation of ``fork`` is a wrapper for :func:`fork_and_watch`
                when the environment variable ``GEVENT_NOWAITPID`` is *not* defined.
                This is the default and should be used by most applications.

                .. versionchanged:: 1.1b2
                """
                return fork_and_watch(*args, **kwargs)

            if 'forkpty' in __implements__:
                def forkpty(*args, **kwargs):
                    pass
            __implements__.append("waitpid")

            if hasattr(os, 'posix_spawn'):
                _raw_posix_spawn = os.posix_spawn
                _raw_posix_spawnp = os.posix_spawnp



                __implements__.append("posix_spawn")
                __implements__.append("posix_spawnp")
        else:
            def fork():
                """
                Forks a child process, initializes gevent in the child,
                but *does not* prepare the parent to wait for the child or receive SIGCHLD.

                This implementation of ``fork`` is a wrapper for :func:`fork_gevent`
                when the environment variable ``GEVENT_NOWAITPID`` *is* defined.
                This is not recommended for most applications.
                """
                return fork_gevent()

            if 'forkpty' in __implements__:
                def forkpty():
                    pass
            __extensions__.append("waitpid")

else:
    __implements__.remove('fork')


__imports__ = copy_globals(os, globals(),
                           names_to_ignore=__implements__ + __extensions__,
                           dunder_names_to_keep=())

__all__ = list(set(__implements__ + __extensions__))
