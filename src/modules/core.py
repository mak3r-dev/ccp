"""
Core
----

A dedicated Module that implements utilities and necessities for Back End Modules
"""

from abc import ABCMeta, abstractmethod

# ------------------------------------------------------------- #
# 1. Core : Utils Base
# ------------------------------------------------------------- #
class Logger:
    pass

class Auth:
    pass

class RoleValidator(metaclass=ABCMeta):

    @abstractmethod
    def verify(): pass

# ------------------------------------------------------------- #
# 2. Core : Utils Definitions
# ------------------------------------------------------------- #
class MCARole(RoleValidator):

    # override
    def verify():
        pass
