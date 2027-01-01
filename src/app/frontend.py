"""
Front End App
------------

The main entry point to the front end application
A core app module that implements the application management interfaces, in conjuction with other core modules.

Example
-------

```
from frontend import FrontEndApp

if __name__ == '__main__:
    app = FrontEndApp()
    # other config code here ------ #
    # other config code here ------ #
    app.run()
```
"""

# ------------------------------------------------------------- #
# 1. Module Imports
# ------------------------------------------------------------- #
import sys

from ._core._frontend.registry import workers
from ._core._frontend.functional import (
    QApplication, FrontEndGUI, BackEndGUI, Secret, TypeVar, Signal, QObject,
    WorkerSignals, Slot, app_signal, Cookies, BoundGUI, BoundData, BoundState,
    Entry, Target, Error, Hooks, Callable
)

from PySide6.QtCore import QThreadPool
from PySide6.QtWidgets import QMainWindow 

# ------------------------------------------------------------- #
# 1. Core : FrontEndApp Base
# ------------------------------------------------------------- #
class MainWindow(QMainWindow):
    """ Defines the main window for the application"""
    
    def __init__(self, ui_main_window : object):
        super().__init__()

        self.ui = ui_main_window()
        self.ui.setupUi(self)

class FrontEndApp:
    """ Front end app definition, front end orchestration happens here"""
    __slots__ = ("main_window")

    # --------------------------------------------------------- #
    pyqt_app : QApplication = QApplication(sys.argv)
    thread_pool : QThreadPool = QThreadPool()
    # --------------------------------------------------------- #
    
    def __init__(self, baseUI : MainWindow):
        assert baseUI, "Must define a baseUI"

        self.main_window : MainWindow = baseUI
        app_signal.receive.connect(self.handle_request)

    @Slot(object)
    def handle_request(self, request_gui : FrontEndGUI | BackEndGUI) -> None:  
        sig = WorkerSignals()
        
        request_worker = workers.create(request_gui.req_worker, request_gui, sig)
        response_worker = workers.create(request_gui.res_worker, request_gui, sig)
        
        self.thread_pool.start(request_worker)

    def run(self) -> None:
        self.main_window.show()
        sys.exit(self.pyqt_app.exec())