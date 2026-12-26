from ..src.ui.cwidgets.test import PassField, MainButton, UsernameField, TestPage
from ..src.app.frontend import FrontEndApp

if __name__ == "__main__":
    Fapp = FrontEndApp()

    # simulate pyside6 calls
    m  = MainButton()
    p = PassField()
    u = UsernameField()
    t = TestPage()

    # simulate action resolution
    m.send()

    # run app
    Fapp.run()