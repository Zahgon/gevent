# -*- coding: utf-8 -*-
import logging

logger = logging.getLogger(__name__)

class _BadImplements(AttributeError):

    def __init__(self, module):
        AttributeError.__init__(
            self,
            "Module %r has a bad or missing value for __implements__" % (module,)
        )

class MonkeyPatchWarning(RuntimeWarning):
    pass
