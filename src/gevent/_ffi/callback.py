from __future__ import absolute_import
from __future__ import print_function

from zope.interface import implementer

from gevent._interfaces import ICallback

__all__ = [
    'callback',
]


@implementer(ICallback)
class callback(object):

    __slots__ = ('callback', 'args')

    def __init__(self, cb, args):
        self.callback = cb
        self.args = args

    def stop(self):
        self.callback = None
        self.args = None

    close = stop


    def __bool__(self):
        return self.args is not None



    def __repr__(self):
        result = "<%s at 0x%x" % (self.__class__.__name__, id(self))
        if self.pending:
            result += " pending"
        if self.callback is not None:
            result += " callback=%r" % (self.callback, )
        if self.args is not None:
            result += " args=%r" % (self.args, )
        if self.callback is None and self.args is None:
            result += " stopped"
        return result + ">"
