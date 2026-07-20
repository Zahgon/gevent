
import sys


class _Default(object):

    def __init__(self, value):
        self.value = value

class _ModuleProxy(object):

    __slots__ = ('_this_mod', '_stdlib_support')

    def __init__(self):
        self._this_mod = sys.modules[__name__]
        self._stdlib_support = self


    def __getattr__(self, name):
        try:
            local_val = getattr(self._this_mod, name)
        except AttributeError:
            return getattr(self.__get_stdlib_support(), name)

        if isinstance(local_val, _Default):
            try:
                return getattr(self.__get_stdlib_support(), name)
            except AttributeError:
                return local_val.value
            return local_val

    def __setattr__(self, name, value):
        if name in _ModuleProxy.__slots__:
            super(_ModuleProxy, self).__setattr__(name, value)
            return
        try:
            setattr(self.__get_stdlib_support(), name, value)
        except AttributeError:
            setattr(self._this_mod, name, value)
        else:
            try:
                delattr(self._this_mod, name)
            except AttributeError:
                pass

    def __repr__(self):
        return repr(self._this_mod)

HOSTv6 = _Default('::1')
HOST = _Default("localhost")
HOSTv4 = _Default("127.0.0.1")
verbose = _Default(False)

@_Default
def is_resource_enabled(_):
    return False

@_Default
def bind_port(sock, host=None): # pragma: no cover
    import socket
    host = host if host is not None else sys.modules[__name__].HOST
    if sock.family == socket.AF_INET and sock.type == socket.SOCK_STREAM:
        if hasattr(socket, 'SO_EXCLUSIVEADDRUSE'):
            sock.setsockopt(socket.SOL_SOCKET, socket.SO_EXCLUSIVEADDRUSE, 1) # pylint:disable=no-member

    sock.bind((host, 0))
    port = sock.getsockname()[1]
    return port



@_Default
def threading_cleanup(*_):
    pass

@_Default
def reap_children():
    pass

gevent_has_setup_resources = False

sys.modules[__name__] = _ModuleProxy()
