# -*- coding: utf-8 -*-

from __future__ import absolute_import, division, print_function



def get_ALL_RESOURCES():
    "Return a fresh list of resource names."

    try:
        from test.libregrtest import ALL_RESOURCES
    except ImportError:



        ALL_RESOURCES = (
            'audio', 'curses', 'largefile', 'network', 'bsddb',
            'decimal', 'cpu', 'subprocess', 'urlfetch', 'gui',
            'xpickle'
        )

    return list(ALL_RESOURCES) + [
        'gevent_monkey',
    ]


def parse_resources(resource_str=None):





    if resource_str is None:
        import os
        resource_str = os.environ.get('GEVENTTEST_USE_RESOURCES')

    resources = get_ALL_RESOURCES()

    if not resource_str:
        return resources

    requested_resources = resource_str.split(',')

    for requested_resource in requested_resources:
        if not requested_resource:
            continue
        if requested_resource == 'all':
            resources = get_ALL_RESOURCES()
        elif requested_resource == 'none':
            resources = []
        elif requested_resource.startswith('-'):
            if requested_resource[1:] in resources:
                resources.remove(requested_resource[1:])
        else:
            resources.append(requested_resource)

    return resources

def unparse_resources(resources):
    """
    Given a list of enabled resources, produce the correct environment variable
    setting to enable (only) that list.
    """

    all_resources = set(get_ALL_RESOURCES())
    enabled = set(resources)

    if enabled == all_resources:
        result = 'all'
    elif resources:
        explicitly_disabled = all_resources - enabled
        result = ''.join(sorted('-' + x for x in explicitly_disabled))
    else:
        result = 'none'
    return result


def setup_resources(resources=None):
    """
    Call either with a list of resources or a resource string.

    If ``None`` is given, get the resource string from the environment.
    """

    if isinstance(resources, str) or resources is None:
        resources = parse_resources(resources)

    from . import support
    support.use_resources = list(resources)
    support.gevent_has_setup_resources = True

    return resources

def ensure_setup_resources():
    from . import support
    if not support.gevent_has_setup_resources:
        setup_resources()

    return support

def exit_without_resource(resource):
    """
    Call this in standalone test modules that can't use unittest.SkipTest.

    Exits with a status of 0 if the resource isn't enabled.
    """

    if not ensure_setup_resources().is_resource_enabled(resource):
        print("Skipped: %r not enabled" % (resource,))
        import sys
        sys.exit(0)


if __name__ == '__main__':
    print(setup_resources())
