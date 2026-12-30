"""
Front End Main
--------------

The Application's Front End Entry point. Runs the frontend application
MUST be executed after setup is complete
"""
from src.app.frontend import MainWindow, FrontEndApp
from src.ui.py.testUI import Ui_MainWindow

# ------------------------------------------------------------- #
# 1. Core : FrontEndApp Run
# ------------------------------------------------------------- #
if __name__ == "__main__":
    main_win = MainWindow(Ui_MainWindow)

    app = FrontEndApp(main_win)
    app.run()
    