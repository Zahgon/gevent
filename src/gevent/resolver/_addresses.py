# -*- coding: utf-8 -*-

from __future__ import absolute_import, division, print_function

import binascii
import re
import struct

from gevent.resolver import hostname_types


class AddressSyntaxError(ValueError):
    pass


def _ipv4_inet_aton(text):
    pass


def _ipv6_inet_aton(text,
                    _v4_ending=re.compile(br'(.*):(\d+\.\d+\.\d+\.\d+)$'),
                    _colon_colon_start=re.compile(br'::.*'),
                    _colon_colon_end=re.compile(br'.*::$')):
    pass


def _is_addr(host, parse=_ipv4_inet_aton):
    if not host or not isinstance(host, hostname_types):
        return False

    try:
        parse(host)
    except AddressSyntaxError:
        return False
    return True

is_ipv4_addr = _is_addr


def is_ipv6_addr(host):
    if host and isinstance(host, hostname_types):
        s = '%' if isinstance(host, str) else b'%'
        host = host.split(s, 1)[0]
    return _is_addr(host, _ipv6_inet_aton)
