from __future__ import absolute_import

import sys

from gevent._config import config
from gevent._util import copy_globals

_core = sys.modules[config.loop.__module__]

copy_globals(_core, globals())

__all__ = _core.__all__ # pylint:disable=no-member
