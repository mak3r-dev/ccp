"""
Functional
----------

Implements necessary interfaces for request handling
A module primarily for the frontend dependency
"""

from .registry import gui, Secret
from typing import ClassVar, Callable
from dataclasses import dataclass

from PySide6.QtWidgets import QWidget
from PySide6.QtCore import Signal, QObject

# ------------------------------------------------------------- #
# 1. Core : Signal Def
# ------------------------------------------------------------- #
class AppSignals(QObject):
    receive : Signal[object] = Signal(object)

app_signal = AppSignals()

# ------------------------------------------------------------- #
# 2. Core : Functional GUI Base
# ------------------------------------------------------------- #
@dataclass(slots=True)
class Binding:
    kind : str
    source: "Definition"
    handler: Callable | None = None

class Definition:
    
    def entry(self, handler : function = None) -> Binding:
        argcount : int = handler.__code__.co_argcount - 1 # - 1, for default 'self'
        assert argcount == 1, f"Entry Handler {handler.__name__!r} takes {argcount} args, need 1"

        return Binding("entries", self, handler)

    def target(self, handler : function = None) -> Binding:
        argcount : int = handler.__code__.co_argcount - 1
        assert argcount == 2, f"Target Handler {handler.__name__!r} takes {argcount} args, need 2"

        return Binding("targets", self, handler)

    def error(self, handler : function = None) -> Binding:
        argcount : int = handler.__code__.co_argcount - 1
        assert argcount == 2, f"Error Handler {handler.__name__!r} takes {argcount} args, need 2"

        return Binding("errors", self, handler)
    
    # --------------------------------------------------------- #
    @classmethod
    def get_def(cls) -> dict[str, dict]:
        return {"entries" : {}, "targets" : {}, "errors" : {}}
    
class FunctionalGUI():
    __slots__ = ("widget")

    widget: ClassVar[type[QWidget]]

    def __new__(cls):
        instance = super().__new__(cls)
        instance.widget = cls.widget() # init pyqt widget

        gui.add(cls.__name__.lower(), instance) # register
        return instance

    def __init_subclass__(cls, definition : bool = False, linked : str = None, *args, **kwargs):
        super().__init_subclass__(*args, **kwargs)
        if definition :  # checks for FrontEnd & BackEnd defs
            return

        # --------------------------------------------------------- #
        cls.linked = linked
        cls.definitions : dict = Definition.get_def()

        for name, item in cls.__dict__.items():

            if isinstance(item, Binding): # store binding definition
                box = cls.definitions[item.kind]
                box[name] = item

        if not cls.widget:
            raise TypeError(f"{cls.__name__!r} is missing widget")

    def send(self): 
        if self.linked:
            linked : FunctionalGUI = gui.get(self.linked)
            app_signal.receive.emit(linked)
            return
        
        # functional gui linked
        app_signal.receive.emit(self)

    # Definition resolvers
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
            print(f"BackEndError {err_message!r} occured")
            return

        bind : Binding = self.definitions["errors"][key]
        obj = bind.source.resolve()

        if bind.handler: 
            bind.handler(self, obj, err_message) # dynamic error handling

    
# --------------------------------------------------------- #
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