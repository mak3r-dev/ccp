# -*- coding: utf-8 -*-

################################################################################
## Form generated from reading UI file 'testUI.ui'
##
## Created by: Qt User Interface Compiler version 6.12.0
##
## WARNING! All changes made in this file will be lost when recompiling UI file!
################################################################################

from PySide6.QtCore import (QCoreApplication, QDate, QDateTime, QLocale,
    QMetaObject, QObject, QPoint, QRect,
    QSize, QTime, QUrl, Qt)
from PySide6.QtGui import (QBrush, QColor, QConicalGradient, QCursor,
    QFont, QFontDatabase, QGradient, QIcon,
    QImage, QKeySequence, QLinearGradient, QPainter,
    QPalette, QPixmap, QRadialGradient, QTransform)
from PySide6.QtWidgets import (QApplication, QFrame, QGridLayout, QHBoxLayout,
    QLabel, QLayout, QMainWindow, QSizePolicy,
    QVBoxLayout, QWidget)

from src.ui.test import (EmailField, Pages, PasswordField, SignInButton,
    TesterButton)

class Ui_MainWindow(object):
    def setupUi(self, MainWindow):
        if not MainWindow.objectName():
            MainWindow.setObjectName(u"MainWindow")
        MainWindow.resize(854, 480)
        MainWindow.setMinimumSize(QSize(854, 480))
        MainWindow.setLayoutDirection(Qt.LayoutDirection.LeftToRight)
        MainWindow.setStyleSheet(u"background : #3F525C")
        self.centralwidget = QWidget(MainWindow)
        self.centralwidget.setObjectName(u"centralwidget")
        self.centralwidget.setStyleSheet(u"background : #3F525C")
        self.horizontalLayout_2 = QHBoxLayout(self.centralwidget)
        self.horizontalLayout_2.setSpacing(0)
        self.horizontalLayout_2.setObjectName(u"horizontalLayout_2")
        self.horizontalLayout_2.setSizeConstraint(QLayout.SizeConstraint.SetNoConstraint)
        self.horizontalLayout_2.setContentsMargins(0, 0, 0, 0)
        self.stackedWidget = Pages(self.centralwidget)
        self.stackedWidget.setObjectName(u"stackedWidget")
        self.login = QWidget()
        self.login.setObjectName(u"login")
        self.horizontalLayout_3 = QHBoxLayout(self.login)
        self.horizontalLayout_3.setObjectName(u"horizontalLayout_3")
        self.horizontalLayout_3.setContentsMargins(0, 0, 0, 0)
        self.LogInPage = QFrame(self.login)
        self.LogInPage.setObjectName(u"LogInPage")
        self.LogInPage.setLayoutDirection(Qt.LayoutDirection.LeftToRight)
        self.LogInPage.setStyleSheet(u"background: None")
        self.LogInPage.setFrameShape(QFrame.Shape.NoFrame)
        self.LogInPage.setFrameShadow(QFrame.Shadow.Raised)
        self.gridLayout = QGridLayout(self.LogInPage)
        self.gridLayout.setObjectName(u"gridLayout")
        self.gridLayout.setContentsMargins(0, 0, 0, -1)
        self.lineEdit = EmailField(self.LogInPage)
        self.lineEdit.setObjectName(u"lineEdit")
        sizePolicy = QSizePolicy(QSizePolicy.Policy.Fixed, QSizePolicy.Policy.Fixed)
        sizePolicy.setHorizontalStretch(0)
        sizePolicy.setVerticalStretch(0)
        sizePolicy.setHeightForWidth(self.lineEdit.sizePolicy().hasHeightForWidth())
        self.lineEdit.setSizePolicy(sizePolicy)
        self.lineEdit.setMinimumSize(QSize(300, 40))
        font = QFont()
        font.setBold(False)
        self.lineEdit.setFont(font)
        self.lineEdit.setStyleSheet(u"background-color: #f0f0f0;\n"
"border: 1px solid #ccc;\n"
"border-radius: 20px;\n"
"color : Black;\n"
"padding : 10px;")

        self.gridLayout.addWidget(self.lineEdit, 1, 0, 1, 1)

        self.lineEdit_2 = PasswordField(self.LogInPage)
        self.lineEdit_2.setObjectName(u"lineEdit_2")
        sizePolicy.setHeightForWidth(self.lineEdit_2.sizePolicy().hasHeightForWidth())
        self.lineEdit_2.setSizePolicy(sizePolicy)
        self.lineEdit_2.setMinimumSize(QSize(300, 40))
        self.lineEdit_2.setStyleSheet(u"background-color: #f0f0f0;\n"
"border: 1px solid #ccc;\n"
"border-radius: 20px;\n"
"color : Black;\n"
"padding : 10px;")

        self.gridLayout.addWidget(self.lineEdit_2, 2, 0, 1, 1)

        self.frame_2 = QFrame(self.LogInPage)
        self.frame_2.setObjectName(u"frame_2")
        sizePolicy1 = QSizePolicy(QSizePolicy.Policy.Preferred, QSizePolicy.Policy.Fixed)
        sizePolicy1.setHorizontalStretch(0)
        sizePolicy1.setVerticalStretch(0)
        sizePolicy1.setHeightForWidth(self.frame_2.sizePolicy().hasHeightForWidth())
        self.frame_2.setSizePolicy(sizePolicy1)
        self.frame_2.setFrameShape(QFrame.Shape.NoFrame)
        self.frame_2.setFrameShadow(QFrame.Shadow.Plain)
        self.frame_2.setLineWidth(0)
        self.verticalLayout = QVBoxLayout(self.frame_2)
        self.verticalLayout.setObjectName(u"verticalLayout")
        self.verticalLayout.setContentsMargins(0, 40, 0, -1)
        self.pushButton = SignInButton(self.frame_2)
        self.pushButton.setObjectName(u"pushButton")
        sizePolicy.setHeightForWidth(self.pushButton.sizePolicy().hasHeightForWidth())
        self.pushButton.setSizePolicy(sizePolicy)
        self.pushButton.setMinimumSize(QSize(300, 40))
        self.pushButton.setStyleSheet(u"border-radius: 20px;\n"
"color: black;\n"
"background : #4AA7E9;")

        self.verticalLayout.addWidget(self.pushButton, 0, Qt.AlignmentFlag.AlignHCenter)


        self.gridLayout.addWidget(self.frame_2, 3, 0, 1, 1)

        self.frame_3 = QFrame(self.LogInPage)
        self.frame_3.setObjectName(u"frame_3")
        sizePolicy1.setHeightForWidth(self.frame_3.sizePolicy().hasHeightForWidth())
        self.frame_3.setSizePolicy(sizePolicy1)
        self.frame_3.setFrameShape(QFrame.Shape.NoFrame)
        self.frame_3.setFrameShadow(QFrame.Shadow.Raised)
        self.horizontalLayout = QHBoxLayout(self.frame_3)
        self.horizontalLayout.setObjectName(u"horizontalLayout")
        self.horizontalLayout.setContentsMargins(-1, -1, -1, 20)
        self.label = QLabel(self.frame_3)
        self.label.setObjectName(u"label")
        sizePolicy1.setHeightForWidth(self.label.sizePolicy().hasHeightForWidth())
        self.label.setSizePolicy(sizePolicy1)
        font1 = QFont()
        font1.setFamilies([u"Segoe UI"])
        font1.setPointSize(24)
        self.label.setFont(font1)
        self.label.setStyleSheet(u"color : black;\n"
"")

        self.horizontalLayout.addWidget(self.label, 0, Qt.AlignmentFlag.AlignHCenter)


        self.gridLayout.addWidget(self.frame_3, 0, 0, 1, 1, Qt.AlignmentFlag.AlignHCenter)


        self.horizontalLayout_3.addWidget(self.LogInPage, 0, Qt.AlignmentFlag.AlignVCenter)

        self.stackedWidget.addWidget(self.login)
        self.admin = QWidget()
        self.admin.setObjectName(u"admin")
        self.vboxLayout = QVBoxLayout(self.admin)
        self.vboxLayout.setObjectName(u"vboxLayout")
        self.vboxLayout.setContentsMargins(0, 0, 0, 0)
        self.frame = QFrame(self.admin)
        self.frame.setObjectName(u"frame")
        self.frame.setStyleSheet(u"background : #9D9B9B")
        self.frame.setFrameShape(QFrame.Shape.NoFrame)
        self.frame.setFrameShadow(QFrame.Shadow.Raised)
        self.horizontalLayout_4 = QHBoxLayout(self.frame)
        self.horizontalLayout_4.setObjectName(u"horizontalLayout_4")
        self.pushButton_2 = TesterButton(self.frame)
        self.pushButton_2.setObjectName(u"pushButton_2")
        sizePolicy.setHeightForWidth(self.pushButton_2.sizePolicy().hasHeightForWidth())
        self.pushButton_2.setSizePolicy(sizePolicy)
        self.pushButton_2.setMinimumSize(QSize(300, 40))
        self.pushButton_2.setStyleSheet(u"border-radius : 20px;\n"
"background : #4AA7E9;\n"
"\n"
"QPushButton::hover : {\n"
"	background-color: lightgreen;;\n"
"}\n"
"\n"
"")

        self.horizontalLayout_4.addWidget(self.pushButton_2)


        self.vboxLayout.addWidget(self.frame)

        self.stackedWidget.addWidget(self.admin)

        self.horizontalLayout_2.addWidget(self.stackedWidget)

        MainWindow.setCentralWidget(self.centralwidget)

        self.retranslateUi(MainWindow)

        self.stackedWidget.setCurrentIndex(0)


        QMetaObject.connectSlotsByName(MainWindow)
    # setupUi

    def retranslateUi(self, MainWindow):
        MainWindow.setWindowTitle(QCoreApplication.translate("MainWindow", u"MainWindow", None))
        self.lineEdit.setText("")
        self.lineEdit.setPlaceholderText(QCoreApplication.translate("MainWindow", u"Email", None))
        self.lineEdit_2.setText("")
        self.lineEdit_2.setPlaceholderText(QCoreApplication.translate("MainWindow", u"Password", None))
        self.pushButton.setText(QCoreApplication.translate("MainWindow", u"Sign In", None))
        self.label.setText(QCoreApplication.translate("MainWindow", u"Sign In", None))
        self.pushButton_2.setText(QCoreApplication.translate("MainWindow", u"Test Auth and Role Verifiers", None))
    # retranslateUi

