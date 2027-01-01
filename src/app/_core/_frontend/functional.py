"""
Front End Functionality
-----------------------

Implements necessary interfaces for request handling
A module primarily for the frontend dependency
"""

# ------------------------------------------------------------- #
# 1. Module Import
# ------------------------------------------------------------- #
import requests

from typing import TypeVar, ClassVar, Callable, Self
from dataclasses import dataclass

from .registry import gui, workers, Secret, Cookies
from PySide6.QtWidgets import QApplication
from PySide6.QtCore import QRunnable, Slot, Signal, QObject

# ------------------------------------------------------------- #
# 1. Core : Definitions
# ------------------------------------------------------------- #
R = TypeVar("R", bound=dict[str,dict])

class WorkerSignals(QObject): 
    completed : Signal[dict[str,str]] = Signal(dict)

class AppSignals(QObject): 
    receive : Signal[object] = Signal(object)
app_signal = AppSignals()

# ------------------------------------------------------------- #
# 2. Core : Workers Base
# ------------------------------------------------------------- #
class BaseRequestWorker(QRunnable):

    def __init__(self, funcGui : FunctionalGUI, signals : WorkerSignals):
        super().__init__()

        self.funcGui : FunctionalGUI = funcGui      
        self.signals : WorkerSignals[dict[str,str]] = signals
        self.body : R = Binding.get_bind_types()
        self.compose_data()

    def compose_data(self) -> None: 
        raise NotImplementedError(f"{self.compose_data.__name__} has not been implemented")

    def handle_request(self) -> R:
        raise NotImplementedError(f"{self.initiate.__name__} has not been implemented")

    @Slot()
    def run(self): 
        try:       
            result : R = self.handle_request()
        except Exception as error:
            result : R = {"errors" : {"request" : str(error)}}

        self.signals.completed.emit(result)

class BaseResponseWorker(QObject):

    def __init__(self, funcGui : FunctionalGUI, signals : WorkerSignals) -> None:
        super().__init__(QApplication.instance())

        self.funcGui : FunctionalGUI = funcGui
        self.signals : WorkerSignals[dict[str,str]] = signals

        # ------------------------------------------------------------- #
        signals.completed.connect(self.reciever)

    @Slot(dict)
    def reciever(self, response : R) -> None:
        try:
            self.resolve(response)
        finally:
            self.deleteLater() # one worker per request

    def resolve(self, response : R) -> None:

        # 1. Resolve Errors
        # --------------------------------------------------- #
        if errors := response.get("errors"): # there can ONLY be 1 error field
            message : str = next(iter(errors.values()))
            handlers = self.funcGui.bind_types["errors"].values()

            if not handlers: Error.report(message)
            for bind in handlers:
                bind.resolve(message, self.funcGui)
            return
        
        # 2. Indirect targets first : an auth failure reply also carries 'errors'
        # --------------------------------------------------- #
        if Hooks.dispatch(response["hooks"]):
            return # a hook took over this response
        
        # 3. Resolve the GUI's own targets
        # --------------------------------------------------- #
        returned : dict = response.get("targets", {})
        for key, bind in self.funcGui.bind_types["targets"].items():
            if key not in returned:
                print(f"Response has no value for target {key!r}")
                continue
            bind.resolve(returned[key], self.funcGui)

# ------------------------------------------------------------- #
# 3. Core : Workers Definition
# ------------------------------------------------------------- #
@workers.register
class FrontEndRequestWorker(BaseRequestWorker):

    # override
    def compose_data(self) -> None:
        """ stores for 'target_name', its 'target_value' as entries lack server intermediary """

        gui_entries : dict[str, Binding] = self.funcGui.bind_types["entries"]

        if not gui_entries : return
        for key, bind in gui_entries.items():
            value : tuple[str, str] = bind.resolve(self.funcGui) # In the format (target_name, target_value)
            assert isinstance(value, tuple), f"Wrong entry format for a FrontEnd Worker"

            self.body['entries'][key] = value      
            self.body['targets'][value[0]] = value[1] 

    # override
    def handle_request(self) -> R: return self.body

@workers.register
class BackEndRequestWorker(BaseRequestWorker):
    
    # override
    def compose_data(self): 
        assert self.funcGui.endpoint, f"Wrong BackEnd FunctionalGUI definition"

        # 1. Indirect entries (cookies, ...)
        # --------------------------------------------------- #
        self.body["hooks"].update(Hooks.compose())

        # 2. The GUI's own entries
        # --------------------------------------------------- #
        for key, bind in self.funcGui.bind_types["entries"].items():
            self.body["entries"][key] = bind.resolve(self.funcGui)

        # 3. The GUI's own targets, for the server to fill in
        # --------------------------------------------------- #
        self.body["targets"] = dict.fromkeys(self.funcGui.bind_types["targets"])

    # override
    def handle_request(self):
        reply = requests.post(url= f"{self.funcGui.endpoint}?self=abc", json=self.body, timeout=10)

        data : dict = reply.json()
        if not reply.ok:
            data.setdefault("errors", {"http" : f"Server returned {reply.status_code}"})

        return data

@workers.register
class ResponseWorker(BaseResponseWorker):
    pass

# ------------------------------------------------------------- #
# 4. Core : Bounds
# ------------------------------------------------------------- #
class Bounds: 
    """ Anything that can hand a binding its object """
    def resolve() -> object: ...

@dataclass(slots=True)
class BoundState(Bounds):
    state: Secret
    def resolve(self) -> Secret: return self.state

@dataclass(slots=True)
class BoundGUI(Bounds):
    key: str
    def resolve(self) -> FunctionalGUI: return gui.get(self.key)

@dataclass(slots=True)
class BoundData(Bounds):
    bounded: object
    def resolve(self) -> object: return self.bounded

# ------------------------------------------------------------- #
#5. Core : Bindings
# ------------------------------------------------------------- #
@dataclass(slots=True)
class Binding:
    """
    Where an object comes from (source) and what to do with it (handler).
    GUI bindings pass the owning GUI as 'self', Hook bindings have no owner.
    A Binding is its own decorator.
    """

    source : Bounds
    handler : Callable | None = None
    name : str | None = None       
    owned : bool = True 

    kind : ClassVar[str]
    params : ClassVar[int] 

    @classmethod
    def get_bind_types(cls) -> dict[str, dict]:
        return {"entries" : {}, "targets" : {}, "errors" : {}, "hooks" : {}}
    
    def __call__(self, func : Callable) -> Self:
        expected : int = self.params + self.owned
        argcount : int = func.__code__.co_argcount
        assert argcount == expected, f"{type(self).__name__} Handler {func.__name__!r} takes {argcount} args, need {expected}"

        self.handler = func
        return self

@dataclass(slots=True)       
class Entry(Binding):  
    """ Bind Level - A Bind is defined once in its bind_type """
    kind : str = "entries"
    params = 1

    def resolve(self, *owner):
        obj = self.source.resolve()
        return self.handler(*owner, obj) if self.handler else obj
    
@dataclass(slots=True)
class Target(Binding): 
    """ Bind Level - A Bind is defined once in its bind_type """
    kind = "targets"
    params = 2

    final : bool = False            # hooks only : stop after this one
    def resolve(self, value, *owner):
        assert self.handler, "Targets must define a handler"
        self.handler(*owner, self.source.resolve(), value)

@dataclass(slots=True)
class Error(Binding): 
    """ Bind Level - A Bind is defined once in its bind_type """
    kind : str = "errors"
    params = 2
    
    def resolve(self, message : str, *owner):
        if self.handler:
            self.handler(*owner, self.source.resolve(), message)
            return
        self.report(message)

    @staticmethod
    def report(message : str):
        print(
            f"------------------------------------------\n"
            f"An Error occured whilst handling a request\n"
            f"------------------------------------------\n"
            f"INFO : {message}\n"
        )

# ------------------------------------------------------------- #
# 5. Core : Hooks
# ------------------------------------------------------------- #   
class Hooks: 

    """ 
    App wide bindings : applied to every BackEnd request and its response, uses the same key for entries & targets. An undefined entry with a defined target is not handled, and viceversa
    """
    _binds : ClassVar[dict] = Binding.get_bind_types()

    @classmethod
    def entry(cls, key : str, source : Bounds) -> Entry:
        assert key not in cls._binds and key not in cls._binds["entries"], f"{key!r} is reserved or taken"

        bind = cls._binds["entries"][key] = Entry(source, owned=False)
        return bind

    @classmethod
    def target(cls, key : str, source : Bounds, final : bool = False) -> Target:
        assert key not in cls._binds and key not in cls._binds["targets"], f"{key!r} is reserved or taken"

        bind = cls._binds["targets"][key] = Target(source, owned=False, final=final)
        return bind

    @classmethod
    def compose(cls) -> dict:
        return {key : bind.resolve() for key, bind in cls._binds["entries"].items()}

    @classmethod
    def dispatch(cls, response : dict) -> bool:
        taken_over : bool = False
        for key, bind in cls._binds["targets"].items():
            if response.get(key):
                bind.resolve(response[key])
                taken_over = taken_over or bind.final
        return taken_over

# ------------------------------------------------------------- #
# 6. Core : FunctionalGUI
# ------------------------------------------------------------- #
class FunctionalGUI:

    def __new__(cls, *args, **kwargs):
        instance = super().__new__(cls)
        gui.add(cls.__name__.lower(), instance)
        return instance

    def __init_subclass__(cls, definition : bool = False, linked : str = None, *args, **kwargs):
        if definition : 
            assert hasattr(cls, "req_worker") and hasattr(cls, "res_worker"), f"Invalid FunctionalGUI definition"
            return
        
        cls.bind_types : dict = Binding.get_bind_types()
        cls.linked = linked

        members : dict = {}
        for klass in reversed(cls.__mro__):
            members.update(vars(klass))

        for name, item in members.items():
            if isinstance(item, Binding):
                cls.bind_types[item.kind][item.name or name] = item

    @Slot(object)
    def send(self): 
        if self.linked:
            linked : FunctionalGUI = gui.get(self.linked)
            app_signal.receive.emit(linked)
            return
        
        app_signal.receive.emit(self)

# ------------------------------------------------------------- #
# 7. Core : Functional GUI Defs
# ------------------------------------------------------------- #
class FrontEndGUI(FunctionalGUI, definition=True):
    req_worker : ClassVar[str] = "FrontEndRequestWorker"
    res_worker : ClassVar[str] = "ResponseWorker"

class BackEndGUI(FunctionalGUI, definition=True):    
    endpoint: ClassVar[str]

    req_worker : ClassVar[str] = "BackEndRequestWorker"
    res_worker : ClassVar[str] = "ResponseWorker"

    def __init_subclass__(cls, *args, **kwargs):
        assert hasattr(cls, "endpoint"), f"{cls.__name__!r} is missing endpoint"
        super().__init_subclass__(*args, **kwargs) # run shared definition check