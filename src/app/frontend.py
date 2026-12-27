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

import sys

from .__core.registry import workers, States, Cookies
from .__core.functional import (
    QApplication, QWidget, FrontEndGUI, BackEndGUI, Secret, TypeVar, StateDef, GuiDef, DataDef, Signal, QObject,
    WorkerSignals, app_signal, Slot
)

from PySide6.QtWidgets import (
    QVBoxLayout, QHBoxLayout, QFrame, QPushButton, QRadioButton, QCheckBox, QDial, QLabel, QLayout
)

from PySide6.QtCore import QThreadPool
# ------------------------------------------------------------- #
# 1. Core : Type definition
# ------------------------------------------------------------- #
ETPARAM = TypeVar("ETPARAM", bound = FrontEndGUI | BackEndGUI | Secret)

# ------------------------------------------------------------- #
# 2. Core : FrontEndApp Base
# ------------------------------------------------------------- #
class FrontEndApp:
    """ Front end app definition, front end orchestration happens here"""
    __slots__ = ("queue")

    # --------------------------------------------------------- #
    pyqt_app : QApplication = QApplication(sys.argv)
    thread_pool : QThreadPool = QThreadPool()
    # --------------------------------------------------------- #
    
    def __init__(self):
        app_signal.receive.connect(self.handle_request)

    @Slot(object)
    def handle_request(self, request_gui : FrontEndGUI | BackEndGUI) -> None:       

        sig = WorkerSignals()
        
        request_worker = workers.get_new_(request_gui.request_worker_info, request_gui, sig)
        response_worker = workers.get_new_(request_gui.response_worker_info, request_gui, sig)

        self.thread_pool.globalInstance().start(request_worker)

    def run(self) -> None:
        sys.exit(self.pyqt_app.exec())