"""
Front End Functionality
-----------------------

Implements necessary interfaces for request handling
A module primarily for the frontend dependency
"""

# ------------------------------------------------------------- #
# 1. Module Import
# ------------------------------------------------------------- #
import requests, json

from typing import TypeVar, ClassVar, Callable
from dataclasses import dataclass
from enum import Enum

from .registry import gui, Factories, Secret, Cookies
from PySide6.QtWidgets import QApplication, QWidget
from PySide6.QtCore import QRunnable, Slot, Signal, QObject

# ------------------------------------------------------------- #
# 1. Core : Workers Base
# ------------------------------------------------------------- #
R = TypeVar("R", bound=dict[str,dict])

class WorkerSignals(QObject): 
    completed : Signal[dict[str,str]] = Signal(dict)

class WorkerType(Enum):
    Shared = "SharedWorkers"
    FrontEnd = "FrontEndWorkers"
    BackEnd = "BackEndWorkers"

class RequestWorker(QRunnable):

    def __init__(self, funcGUI : FunctionalGUI, signals : WorkerSignals):
        super().__init__()

        self.funcGUI : FunctionalGUI = funcGUI      
        self.signals : WorkerSignals[dict[str,str]] = signals
        self.body : R = Definition.get_def()
    
    def compose_data(self) -> None: 
        raise NotImplementedError(f"{self.compose_data.__name__} has not been implemented")

    def handle_request(self) -> R:
        raise NotImplementedError(f"{self.initiate.__name__} has not been implemented")

    @Slot()
    def run(self): 
        self.compose_data()
        result : R = self.handle_request()
        self.signals.completed.emit(result)

@Factories.SharedWorkers.register
class ResponseWorker(QObject):

    def __init__(self, funcGUI : FunctionalGUI, signals : WorkerSignals) -> None:
        super().__init__(QApplication.instance())

        self.funcGUI : FunctionalGUI = funcGUI
        self.signals : WorkerSignals[dict[str,str]] = signals

        # ------------------------------------------------------------- #
        signals.completed.connect(self.reciever)

    @Slot(dict)
    def reciever(self, response : R) -> None:
        
        # 1. Resolve Errors - For BackEnd
        # --------------------------------------------------- #
        if response.get("errors") : # handle error, they can ONLY be 1 error field
            error : str = list(response["errors"].values())[0]
            self.funcGUI.resolve_error(key="error", err_message=error)

            return # stop response handling

        # 2. Unpack cookies - For BackEnd
        # --------------------------------------------------- #
        if cookies := response.get("cookies"):
            Cookies.unpack(cookies)
    
        # 3. Resolve Targets
        # --------------------------------------------------- #     
        if not (targets := self.funcGUI.definitions["targets"]): 
            return

        # in the format (target, target_returned_value)
        for key in targets.keys():
            self.funcGUI.resolve_target(key=key, value=response["targets"][key])

# ------------------------------------------------------------- #
# 2. Core : Workers Definition
# ------------------------------------------------------------- #
@Factories.FrontEndWorkers.register
class FrontEndRequestWorker(RequestWorker):

    # override
    def compose_data(self) -> None:
        gui_entries = self.funcGUI.definitions["entries"]
        if not gui_entries : return
        
        for key in gui_entries.keys():
            value : tuple[str, str] = self.funcGUI.resolve_entry(key) # In the format (target_name, target_value)
            
            assert isinstance(value, tuple), f"Wrong entry format for a FrontEnd Worker"
            self.body['entries'][key] = value 
            
            # stores for 'target_name', its 'target_value' as entries lack server intermediariary
            self.body['targets'][value[0]] = value[1] 

    # override
    def handle_request(self) -> R: return self.body

@Factories.BackEndWorkers.register
class BackEndRequestWorker(RequestWorker):
    
    # override
    def compose_data(self): 
        assert self.funcGUI.endpoint, f"Wrong BackEnd FunctionalGUI definition"

        # 1. Update body
        # --------------------------------------------------- #
        self.body["cookies"] = Cookies.pack()
        
        # 2. Populate entries and targets
        # --------------------------------------------------- #
        entries : list[str] = list(self.funcGUI.definitions["entries"].keys())
        targets : list[str] = list(self.funcGUI.definitions["targets"].keys())
       
        assert targets, "Back End GUI must define targets"
        
        entries_len, targets_len = len(entries), len(targets)
        max_len : int = max(entries_len, targets_len) 
        for i in range(max_len):

            # entries
            if i < entries_len:
                key : str = entries[i]
                value : str = self.funcGUI.resolve_entry(key)
                
                assert isinstance(value, str), f"Wrong entry format for a BackEnd Worker"
                self.body["entries"][key] = value

            # targets
            if i < targets_len:
                key : str = targets[i]
                self.body["targets"][key] = None

    # override
    def handle_request(self):
        # blocking action
        response = requests.post(url= f"{self.funcGUI.endpoint}?self=abc", json=self.body) 
        return json.loads(response.text) # return data
    
# ------------------------------------------------------------- #
# 3. Core : Functional GUI Base
# ------------------------------------------------------------- #
class AppSignals(QObject): 
    receive : Signal[object] = Signal(object)

app_signal = AppSignals()

@dataclass(slots=True)
class Binding:
    kind : str
    source: "Definition"
    handler: Callable | None = None

class Definition:
    
    def entry(self, handler : function = None) -> Binding:
        argcount : int = handler.__code__.co_argcount
        assert argcount == 2, f"Entry Handler {handler.__name__!r} takes {argcount} args, need 2"

        return Binding("entries", self, handler)

    def target(self, handler : function = None) -> Binding:
        argcount : int = handler.__code__.co_argcount
        assert argcount == 3, f"Target Handler {handler.__name__!r} takes {argcount} args, need 3"

        return Binding("targets", self, handler)

    def error(self, handler : function = None) -> Binding:
        argcount : int = handler.__code__.co_argcount 
        assert argcount == 3, f"Error Handler {handler.__name__!r} takes {argcount} args, need 3"

        return Binding("errors", self, handler)
    
    @classmethod
    def get_def(cls) -> dict[str, dict]:
        return {"entries" : {}, "targets" : {}, "errors" : {}}

class CommonFunctionality: pass
class FunctionalGUI:

    def __new__(cls, *args, **kwargs):
        instance = super().__new__(cls)
        gui.add(cls.__name__.lower(), instance)
        return instance

    def __init_subclass__(cls, definition : bool = False, linked : str = None, *args, **kwargs):
        super().__init_subclass__(*args, **kwargs)
        if definition : 
            assert hasattr(cls, "request_worker_info") and hasattr(cls, "response_worker_info"), f"Invalid FunctionalGUI definition"
            return
        
        cls.definitions : dict = Definition.get_def()
        cls.linked = linked

        merged = cls.__dict__
        for kclass in cls.__mro__:
            if not issubclass(kclass, CommonFunctionality): continue

            for name, obj in kclass.__dict__.items():
                if isinstance(obj, Binding):
                    box = cls.definitions[obj.kind]
                    box[name] = obj

        for name, item in merged.items():
            if isinstance(item, Binding):
                box = cls.definitions[item.kind]
                box[name] = item

    @Slot(object)
    def send(self): 
        if self.linked:
            linked : FunctionalGUI = gui.get(self.linked)
            app_signal.receive.emit(linked)
            return
        
        app_signal.receive.emit(self)

    # --------------------------------------------------------- #
    # Resolvers
    # --------------------------------------------------------- #    
    def resolve_entry(self, key : str) -> str | tuple[str, str]:    
        bind : Binding = self.definitions["entries"][key]
        obj = bind.source.resolve()
        
        if bind.handler: 
            return bind.handler(self, obj) # return dynamic handler data

        return obj # return static data

    def resolve_target(self, key : str, value : str = None) -> None:
        bind : Binding = self.definitions["targets"][key]
        obj = bind.source.resolve()

        assert bind.handler, f"No target handler for {key!r}" # All target needs a handler
        bind.handler(self, obj, value) # handle target / state

    def resolve_error(self, key : str, err_message : str) -> None:
        if not hasattr(self, "error"): # No custom error handler
            print(
                f"------------------------------------------\n"
                f"An Error occured whilst handling a request\n"
                f"------------------------------------------\n"
                f"INFO : {err_message}\n"
            )
            return

        bind : Binding = self.definitions["errors"][key]
        obj = bind.source.resolve()

        if bind.handler: 
            bind.handler(self, obj, err_message) # dynamic error handling

    
# ------------------------------------------------------------- #
# 4. Core : Functional GUI Definitions
# ------------------------------------------------------------- #
class FrontEndGUI(FunctionalGUI, definition=True):
    request_worker_info : ClassVar[tuple] = WorkerType.FrontEnd, "FrontEndRequestWorker"
    response_worker_info : ClassVar[tuple] = WorkerType.Shared, "ResponseWorker"

    def __init_subclass__(cls, *args, **kwargs):
        if hasattr(cls, "endpoint"):
            raise TypeError(f"Invalid Definition for {cls.__name__!r}")
        
        super().__init_subclass__(*args, **kwargs) # run shared definition check

class BackEndGUI(FunctionalGUI, definition=True):    
    endpoint: ClassVar[str]
    request_worker_info : ClassVar[tuple] = WorkerType.BackEnd, "BackEndRequestWorker"
    response_worker_info : ClassVar[tuple] = WorkerType.Shared, "ResponseWorker"

    def __init_subclass__(cls, *args, **kwargs):
        if not hasattr(cls, "endpoint"):
            raise TypeError(f"{cls.__name__!r} is missing endpoint")

        super().__init_subclass__(*args, **kwargs) # run shared definition check

# ------------------------------------------------------------- #
@dataclass(slots=True)
class StateDef(Definition):
    state: Secret

    def resolve(self) -> Secret: 
        return self.state

@dataclass(slots=True)
class GuiDef(Definition):
    key: str

    def resolve(self) -> FunctionalGUI: 
        return gui.get(self.key)

@dataclass(slots=True)
class DataDef(Definition):
    data: int | float | str

    def resolve(self) -> int | float | str: 
        return self.data
# ------------------------------------------------------------- #    