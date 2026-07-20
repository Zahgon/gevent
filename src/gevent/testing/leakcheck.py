
import sys
import gc
from functools import wraps
import unittest
import warnings

try:
    import objgraph
except ImportError: # pragma: no cover
    objgraph = None

import gevent
import gevent.core


def ignores_leakcheck(func):
    """
    Ignore the given object during leakchecks.

    Can be applied to a method, in which case the method will run, but
    will not be subject to leak checks.

    If applied to a class, the entire class will be skipped during leakchecks. This
    is intended to be used for classes that are very slow and cause problems such as
    test timeouts; typically it will be used for classes that are subclasses of a base
    class and specify variants of behaviour (such as pool sizes).
    """
    func.ignore_leakcheck = True
    return func

class _RefCountChecker(object):

    IGNORED_TYPES = (tuple, dict,)
    try:
        CALLBACK_KIND = gevent.core.callback
    except AttributeError:
        from gevent._ffi.callback import callback as CALLBACK_KIND


    def __init__(self, testcase, function):
        self.testcase = testcase
        self.function = function
        self.deltas = []
        self.peak_stats = {}

        self.needs_setUp = False








    def __call__(self, args, kwargs):
        for _ in range(3):
            gc.collect()

        growth = self._growth()

        while self._check_deltas(growth):
            self._run_test(args, kwargs)

            growth = self._growth_after()

            self.deltas.append(sum((stat[2] for stat in growth)))


def wrap_refcount(method):

    if objgraph is None or getattr(method, 'ignore_leakcheck', False):
        if objgraph is None:
            warnings.warn("objgraph not available, leakchecks disabled")
        return _method_skipped_during_leakcheck



    return wrapper
