"""
Test Custom Widgets
-------------------

Test custom widget definitions
"""

from ...app.frontend import FrontEndGUI, BackEndGUI, ETPARAM, QWidget, StateDef, GuiDef, Cookies

# ------------------------------------------------------------- #
# 1. Core Definitions
# ------------------------------------------------------------- #
class PassField(FrontEndGUI):
    widget = QWidget

class UsernameField(FrontEndGUI):
    widget = QWidget

class TestPage(FrontEndGUI):
    widget = QWidget

class MainButton(BackEndGUI):
    widget = QWidget
    endpoint = "http://127.0.0.1:8000/user/test"

    def __init__(self):
        self.widget.show()
        
    # 1. Entries
    # -------------------------- #
    @GuiDef(key="UsernameField").entry
    def username(self, entry_obj : ETPARAM) -> str:
        return "Test_username"

    @GuiDef(key="PassField").entry
    def password(self, entry_obj : ETPARAM) -> str:
        return "Test_password"


    # 2. Targets
    # -------------------------- #
    @StateDef(state=Cookies.ACC).target
    def JWT(self, target_obj : ETPARAM, value: str) -> None:
        print("setting JWT")

    @GuiDef("TestPage").target
    def test_page(self, target_obj : ETPARAM, value : str) -> None:
        print("Making test page visible")