"""
Registry
-------

Named lookup for instances and factories, with keyring-backed secrets.
A core.frontend dependency
"""

# ------------------------------------------------------------- #
# 1. Module Import
# ------------------------------------------------------------- #

import keyring

from collections.abc import Callable
from typing import TypeVar, Any, ClassVar
from dataclasses import dataclass
from keyring.errors import PasswordDeleteError

# ------------------------------------------------------------- #
# 2. Module Configuration
# ------------------------------------------------------------- #

app_namespace = "ccp_app"
T = TypeVar("T")

# ------------------------------------------------------------- #
# 1. Core : Registry Base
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

class Factories:
        
    SharedWorkers : Factory = Factory()
    FrontEndWorkers : Factory =  Factory()
    BackEndWorkers : Factory =  Factory()   

    @classmethod
    def get_new_(cls, worker_info : tuple[str, str],  *args, **kwargs) -> T:
        worker_type, worker = worker_info
        assert worker, "No worker defined"

        worker_t : Factory = getattr(cls, worker_type.value)
        assert hasattr(cls, worker_type.value) and worker.lower() in worker_t._items, f"No {worker!r} registered with {worker_type.value!r}"

        return worker_t.create(worker, *args, **kwargs) # a new instance

# ------------------------------------------------------------- #
# 2. Core : Registry Definitions
# ------------------------------------------------------------- #

gui : Registry[object] = Registry()

# ------------------------------------------------------------- #
# 3. Core : Data Base
# ------------------------------------------------------------- #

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

class Data:
    __namespace__ : ClassVar[str]

    def __init_subclass__(cls, *args, **kwargs):
        assert cls.__namespace__, f"No namespace for {cls.__name__}"

    @classmethod
    def pack(cls) -> dict[str, str]:
  
        packed : dict[str, str] = {}
        for key, obj in cls.__dict__.items():
            if not isinstance(obj, Secret) : continue
            packed[obj.name] = obj.get()

        return packed

    @classmethod
    def unpack(cls, values : dict[str, str]) -> None:
        
        for key, obj in cls.__dict__.items():
            if not isinstance(obj, Secret) : continue

            key : str = obj.name
            obj.set(value=values[key])  
  

# ------------------------------------------------------------- #
# 4. Data Definitions
# ------------------------------------------------------------- #
class States(Data):
    __namespace__ : str = f"{app_namespace}/states"

    E = Secret(__namespace__, "e")

class Cookies(Data):
    __namespace__ : str = f"{app_namespace}/cookies"

    ACC = Secret(__namespace__, "access_token")
    REF = Secret(__namespace__, "refresh_token")