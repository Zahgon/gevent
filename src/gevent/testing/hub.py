from __future__ import absolute_import, print_function, division

from contextlib import contextmanager
from gevent.hub import Hub

from .exception import ExpectedException

class QuietHub(Hub):
    _resolver = None
    _threadpool = None

    EXPECTED_TEST_ERROR = (ExpectedException,)
    IGNORE_EXPECTED_TEST_ERROR = False

    @contextmanager
    def ignoring_expected_test_error(self):
        pass

    def handle_error(self, context, type, value, tb):
        type, value, tb = self._normalize_exception(type, value, tb)
        if self.IGNORE_EXPECTED_TEST_ERROR and issubclass(type, self.EXPECTED_TEST_ERROR):
            return
        return Hub.handle_error(self, context, type, value, tb)

    def print_exception(self, context, t, v, tb):
        t, v, tb = self._normalize_exception(t, v, tb)
        if issubclass(t, self.EXPECTED_TEST_ERROR):
            return
        return Hub.print_exception(self, context, t, v, tb)
