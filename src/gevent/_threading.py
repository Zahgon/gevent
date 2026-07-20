from __future__ import absolute_import

from collections import deque

from gevent import monkey
from gevent._compat import thread_mod_name

__all__ = [
    'Lock',
    'Queue',
    'EmptyTimeout',
]


start_new_thread, Lock, get_thread_ident, = monkey.get_original(thread_mod_name, [
    'start_new_thread', 'allocate_lock', 'get_ident',
])




class _Condition(object):


    __slots__ = (
        '_lock',
        '_waiters',
    )

    def __init__(self, lock):
        self._lock = lock
        self._waiters = []


    def __enter__(self):
        return self._lock.__enter__()

    def __exit__(self, t, v, tb):
        return self._lock.__exit__(t, v, tb)

    def __repr__(self):
        return "<Condition(%s, %d)>" % (self._lock, len(self._waiters))

    def wait(self, wait_lock, timeout=-1, _wait_for_notify=acquire_with_timeout):
        gevent_threadpool_worker_idle = True # pylint:disable=unused-variable

        wait_lock.acquire()
        self._waiters.append(wait_lock)

        self._lock.release()
        try:
            notified = _wait_for_notify(wait_lock, timeout)
        finally:
            self._lock.acquire()

        if not notified:
            notified = wait_lock.acquire(False)
        if not notified:
            self._waiters.remove(wait_lock)
            wait_lock.release()
        else:
            wait_lock.release()
        return notified

    def notify_one(self):
        try:
            waiter = self._waiters.pop()
        except IndexError:
            pass
        else:
            waiter.release()

class EmptyTimeout(Exception):
    pass


class Queue(object):

    __slots__ = ('_queue', '_mutex', '_not_empty', 'unfinished_tasks')

    def __init__(self):
        self._queue = deque()
        self._mutex = Lock()
        self._not_empty = _Condition(self._mutex)

        self.unfinished_tasks = 0

    def task_done(self):
        """Indicate that a formerly enqueued task is complete.

        Used by Queue consumer threads.  For each get() used to fetch a task,
        a subsequent call to task_done() tells the queue that the processing
        on the task is complete.

        If a join() is currently blocking, it will resume when all items
        have been processed (meaning that a task_done() call was received
        for every item that had been put() into the queue).

        Raises a ValueError if called more times than there were items
        placed in the queue.
        """
        with self._mutex:
            unfinished = self.unfinished_tasks - 1
            if unfinished <= 0:
                if unfinished < 0:
                    raise ValueError(
                        'task_done() called too many times; %s remaining tasks' % (
                            self.unfinished_tasks
                        )
                    )
            self.unfinished_tasks = unfinished

    def qsize(self, len=len):
        """Return the approximate size of the queue (not reliable!)."""
        return len(self._queue)

    def empty(self):
        pass

    def full(self):
        """Return True if the queue is full, False otherwise (not reliable!)."""
        return False

    def put(self, item):
        """Put an item into the queue.
        """
        with self._mutex:
            self._queue.append(item)
            self.unfinished_tasks += 1
            self._not_empty.notify_one()

    def get(self, cookie, timeout=-1):
        """
        Remove and return an item from the queue.

        If *timeout* is given, and is not -1, then we will
        attempt to wait for only that many seconds to get an item.
        If those seconds elapse and no item has become available,
        raises :class:`EmptyTimeout`.
        """
        with self._mutex:
            while not self._queue:
                notified = self._not_empty.wait(cookie, timeout)
                if not notified and not self._queue:
                    raise EmptyTimeout
            item = self._queue.popleft()
            return item

    def allocate_cookie(self):
        """
        Create and return the *cookie* to pass to `get()`.

        Each thread that will use `get` needs a distinct cookie.
        """
        return Lock()

    def kill(self):
        """
        Call to destroy this object.

        Use this when it's not possible to safely drain the queue, e.g.,
        after a fork when the locks are in an uncertain state.
        """
        self._queue = None
        self._mutex = None
        self._not_empty = None
        self.unfinished_tasks = None
