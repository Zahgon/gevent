from __future__ import absolute_import, print_function, division

from functools import wraps

from gevent.hub import _get_hub

from .hub import QuietHub

from .patched_tests_setup import get_switch_expected





class CountingHub(QuietHub):

    switch_count = 0

    def switch(self, *args):
        self.switch_count += 1
        return QuietHub.switch(self, *args)
