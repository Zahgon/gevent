from __future__ import absolute_import, print_function, division

import sys
import functools
import unittest

from . import sysinfo
from . import six

class FlakyAssertionError(AssertionError):
    pass


class FlakyTest(unittest.SkipTest):
    pass

class FlakyTestRaceCondition(FlakyTest):
    pass

class FlakyTestTimeout(FlakyTest):
    pass

class FlakyTestCrashes(FlakyTest):
    pass


reraiseFlakyTestTimeout = reraiseFlakyTestRaceCondition
reraiseFlakyTestRaceConditionLibuv = reraiseFlakyTestRaceCondition
reraiseFlakyTestTimeoutLibuv = reraiseFlakyTestRaceCondition

if sysinfo.RUNNING_ON_CI or (sysinfo.PYPY and sysinfo.WIN):


    if sysinfo.LIBUV:
        reraiseFlakyTestRaceConditionLibuv = reraiseFlakyTestRaceCondition
        reraiseFlakyTestTimeoutLibuv = reraiseFlakyTestTimeout


def reraises_flaky_timeout(exc_kind=AssertionError, _func=reraiseFlakyTestTimeout):


    return wrapper

def reraises_flaky_race_condition(exc_kind=AssertionError):
    return reraises_flaky_timeout(exc_kind, _func=reraiseFlakyTestRaceCondition)
