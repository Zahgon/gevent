from __future__ import print_function
from functools import wraps


def wrap_error_fatal(method):
    from gevent._hub_local import get_hub_class
    system_error = get_hub_class().SYSTEM_ERROR

    return fatal_error_wrapper


def wrap_restore_handle_error(method):
    from gevent._hub_local import get_hub_if_exists
    from gevent import getcurrent

    return restore_fatal_error_wrapper
