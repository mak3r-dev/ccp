"""
Test Custom Widgets
-------------------

Test custom widget definitions
"""

from ..app.frontend import (FrontEndGUI, BackEndGUI, ETPARAM, 
   StateDef, GuiDef, DataDef, Cookies, CommonFunctionality
)

from PySide6.QtWidgets import (QWidget, QPushButton, QLineEdit, QStackedWidget)
# ------------------------------------------------------------- #
# 1. Base Definitions
# ------------------------------------------------------------- #
class AllowAuthLoginRedirect(CommonFunctionality):

    @GuiDef("Pages").target
    def switch_to_login(self, target_obj : ETPARAM, value : str):
        target_obj : Pages = target_obj

        yes : bool = bool(value)
        if yes: target_obj.set_page_to("login")

# ------------------------------------------------------------- #
# 2. Core Definitions
# ------------------------------------------------------------- #
class Pages(FrontEndGUI, QStackedWidget) : 

    def __init__(self, parent):
        self.stacked_pages : dict = {}
        super().__init__(parent)

    def addWidget(self, w):
        super().addWidget(w)
        self.stacked_pages[w.objectName()] = w

    def set_page_to(self, key : str):
        super().setCurrentWidget(self.stacked_pages[key])

class EmailField(FrontEndGUI, QLineEdit): pass
class PasswordField(FrontEndGUI, QLineEdit) : pass

class SignInButton(BackEndGUI, QPushButton) :
    endpoint = "http://127.0.0.1:8000/user/login"

    def __init__(self, parent : QWidget):
        super().__init__(parent)

        self.clicked.connect(self.send)
        
    # 1. Entries
    # ------------------------------ #
    @GuiDef("EmailField").entry
    def username(self, entry_obj : ETPARAM):
        entry_obj : QLineEdit = entry_obj
        return entry_obj.text()

    @GuiDef("PasswordField").entry
    def password(self, entry_obj : ETPARAM):
        entry_obj : QLineEdit = entry_obj
        return entry_obj.text()

    # 2. Targets
    # ------------------------------ #
    @GuiDef("Pages").target
    def set_role_page(self, target_obj : ETPARAM, value : str):
        target_obj : Pages = target_obj
        target_obj.set_page_to(value)

class TesterButton(AllowAuthLoginRedirect, BackEndGUI, QPushButton):
    endpoint = "http://127.0.0.1:8000/user/signup"

    def __init__(self, parent : QWidget):
        super().__init__(parent)

        self.clicked.connect(self.send)

    @DataDef(data=1.1).target
    def test_auth_and_role(self, target_obj : ETPARAM, value : str):
        print("Auth & Role Verification Test Completed!")