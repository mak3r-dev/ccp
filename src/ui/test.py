"""
Test Custom Widgets
-------------------

Test custom widget definitions
"""

from ..app.frontend import (FrontEndGUI, BackEndGUI, 
   Entry, Target, Error, Cookies, Hooks, BoundData, Callable,
   BoundGUI
)

from PySide6.QtWidgets import (QWidget, QPushButton, QLineEdit, QStackedWidget)
# ------------------------------------------------------------- #
# 1. Base Application Hooks
# ------------------------------------------------------------- #
class AppHooks:

    # 1. Cookies Handling
    # ----------------------------------------------------------#
    @Hooks.entry("cookies", source=BoundData(Cookies.pack))
    def pack(func : Callable) -> object:
        return func()   

    @Hooks.target("cookies", source=BoundData(Cookies.unpack))
    def unpack(func : Callable, cookies : dict) -> None:
        func(cookies)  

    # 2. Authentication Hook
    # ----------------------------------------------------------#
    @Hooks.target("auth_required", source=BoundGUI("Pages"), final=True)
    def authenticate(pages : "Pages", value : bool) -> None:
        pages.set_page_to("login") 
    
# ------------------------------------------------------------- #
# 2. Core Definitions
# ------------------------------------------------------------- #
class Pages(FrontEndGUI, QStackedWidget) : 

    def __init__(self, parent):
        self.stacked_pages : dict = {}
        self.current_page : str = "login"
        self.return_page : str = None
        super().__init__(parent)

    def addWidget(self, w):
        super().addWidget(w)
        self.stacked_pages[w.objectName()] = w

    def set_page_to(self, key : str):
        self.return_page = self.current_page
        super().setCurrentWidget(self.stacked_pages[key])
        self.current_page = key

    def get_current(self) -> str:
        return self.current_page

class EmailField(FrontEndGUI, QLineEdit): pass
class PasswordField(FrontEndGUI, QLineEdit) : pass

class SignInButton(BackEndGUI, QPushButton) :
    endpoint = "http://127.0.0.1:8000/user/login"

    def __init__(self, parent : QWidget):
        super().__init__(parent)

        self.clicked.connect(self.send)
        
    # 1. Entries
    # ------------------------------ #
    @Entry(source=BoundGUI("EmailField"))
    def username(self, entry_obj : QLineEdit):
        return entry_obj.text()

    @Entry(source=BoundGUI("PasswordField"))
    def password(self, entry_obj : QLineEdit):
        return entry_obj.text()

    # 2. Targets
    # ------------------------------ #
    @Target(source=BoundGUI("Pages"))
    def set_role_page(self, target_obj : Pages, value : str):
        target_obj.set_page_to(value)

class TesterButton(BackEndGUI, QPushButton):
    endpoint = "http://127.0.0.1:8000/user/signup"

    def __init__(self, parent : QWidget):
        super().__init__(parent)

        self.clicked.connect(self.send)

    @Target(source=BoundData(lambda : print("Auth & Role Verification Test Completed!")))
    def test_auth_and_role(self, func : function, value : str):
        func()