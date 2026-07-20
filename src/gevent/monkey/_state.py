# -*- coding: utf-8 -*-
import logging

logger = logging.getLogger(__name__)


saved:dict = {}


def is_module_patched(mod_name):
    """
    Check if a module has been replaced with a cooperative version.

    :param str mod_name: The name of the standard library module,
        e.g., ``'socket'``.

    """
    return mod_name in saved


def is_object_patched(mod_name, item_name):
    pass


def is_anything_patched():
    pass

def _get_original(name, items):
    d = saved.get(name, {})
    values = []
    module = None
    for item in items:
        if item in d:
            values.append(d[item])
        else:
            if module is None:
                module = __import__(name)
            values.append(getattr(module, item))
    return values

def _save(module, attr_name, item):
    saved.setdefault(module.__name__, {}).setdefault(attr_name, item)
