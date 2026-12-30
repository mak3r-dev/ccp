"""
Back End Main
-------------

The Application's Entry Back End point. Runs the backend application
MUST be executed after setup is complete
"""

from src.app.backend import BackEndApp
from src.modules.user import UserService

# ------------------------------------------------------------- #
# 1. Core : FrontEndApp Run
# ------------------------------------------------------------- #
if __name__ == "__main__":
    app = BackEndApp()
    app.start()
