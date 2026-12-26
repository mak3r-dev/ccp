"""
Registry
-------

Named lookup for instances and factories, with keyring-backed secrets.
A core.frontend dependency
"""

from collections.abc import Callable
from typing import TypeVar, Any
from dataclasses import dataclass

import keyring
from keyring.errors import PasswordDeleteError

app_namespace = "ccp_app" # dedicated namespace
T = TypeVar("T") # Generic[T]

# ------------------------------------------------------------- #
# 1. Core
# ------------------------------------------------------------- #
class Registry[T]:
    """ Base Registry Definition, Lookups are store here """
    __slots__ = ("_items")

    def __init__(self):
        self._items : dict[str, T] = {}

    def add(self, key : str, item : T) -> None:
        if key.lower() in self._items:
            raise KeyError(f"{key!r} is already registered")

        self._items[key.lower()] = item

    def get(self, key : str) -> T:
        try:
            return self._items[key.lower()]
        except KeyError:
            raise KeyError(f"nothing registered as {key!r}")

    def remove(self, key : str) -> None:
        self._items.pop(key.lower(), None)

class Factory(Registry[Callable[..., T]]):
    """ A registry of constructors. Builds a new object on each call """

    def register(self, cls : Callable) : 
        self.add(cls.__name__.lower(), cls)

    def create(self, key : str, *args : Any, **kwargs : Any) -> T:
        return self.get(key)(*args, **kwargs)     

@dataclass(frozen=True)
class Secret:
    """ Keyring-backed string storage. Creating this object writes nothing. """

    namespace : str
    name : str

    def get(self) -> str | None:
        return keyring.get_password(self.namespace, self.name)

    def set(self, value : str) -> None:
        keyring.set_password(self.namespace, self.name, value)

    def remove(self) -> None:
        try:
            keyring.delete_password(self.namespace, self.name)
        except PasswordDeleteError:
           print("password delete error")

# ------------------------------------------------------------- #
# 2. Config Definitions
# ------------------------------------------------------------- #

class WorkerFactories:
        
    SharedWorkers : Factory = Factory()
    FrontEndWorkers : Factory =  Factory()
    BackEndWorkers : Factory =  Factory()   

    # ---------------------------- #
    @classmethod
    def get_new_(cls, worker_info : tuple[str, str],  *args, **kwargs) -> T:
        worker_type, worker = worker_info
        assert worker, "No worker defined"

        worker_t : Factory = getattr(cls, worker_type.value)
        assert hasattr(cls, worker_type.value) and worker.lower() in worker_t._items, f"No {worker!r} registered with {worker_type.value!r}"

        return worker_t.create(worker, *args, **kwargs) # a new instance
   
gui : Registry[object] = Registry()
services : Registry[object] = Registry()
workers : WorkerFactories = WorkerFactories

# ------------------------------------------------------------- #
# 3. Definitions
# ------------------------------------------------------------- #
class States:

    state_namespace : str = f"{app_namespace}/states"

    # --------------------------------------- #
    E = Secret(state_namespace, "e")

class Cookies:

    state_namespace : str = f"{app_namespace}/cookies"

    # --------------------------------------- #
    ACC = Secret(state_namespace, "AccessToken")
    REF = Secret(state_namespace, "RefreshToken")

    # --------------------------------------- #
    @classmethod
    def pack(cls) -> dict[str, str]:
  
        packed : dict[str, str] = {}
        for key, obj in cls.__dict__.items():
            if not isinstance(obj, Secret) : continue

            # ---------------------------- #
            packed[key] = obj.get()

        return packed

    @classmethod
    def unpack(cls, cookies : dict[str, str]) -> None:
        
        for key, value in cookies.items():
            if not (cls_obj := cls.__dict__.get(key)) and not (isinstance(cls_obj, Secret)): 
                return

            cls_obj.set(value=value)

        