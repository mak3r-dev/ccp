"""
Models
------

A collection of SQLAlchemy backed DB ORM models used by the application.

Example
-------

```
from db import Base

class tModel(Base):
    __tablename__ = "test"

    # definitions & more ---------------- #
```
"""
# ------------------------------------------------------------- #
# 1. Module Imports
# ------------------------------------------------------------- #
import datetime, os

from ._core._backend.db import Base

from argon2 import PasswordHasher
from sqlalchemy.orm import Mapped, mapped_column, relationship
from sqlalchemy import (Integer, String, Date, Double, Float, ForeignKey, select)
# -------------------------------------------------------------- #
# 1. Core : Models Definitions
# ------------------------------------------------------------- #


# ------------------------------------------------------------- #
# 2. Core : Models
# ------------------------------------------------------------- #

class Users(Base):
    __tablename__ : str = "users"
    __additions__ : dict = {
        0 : {"first_name" : "john", "last_name" : "star", 
             "DoB" : datetime.datetime(2000,11,23), 
             "email" : os.getenv("admin_john_email"),
             "pass_hash" : PasswordHasher().hash(os.getenv("admin_john_password")),
             "main_number" : os.getenv("admin_john_main_number")
            }
    }

    # --------------------------------------------------------- #
    id : Mapped[int] = mapped_column(Integer, primary_key=True, autoincrement=True)
    first_name : Mapped[str] = mapped_column(String(50), nullable=False)
    last_name : Mapped[str] = mapped_column(String(50), nullable=False, default="None")
    email : Mapped[str] = mapped_column(String(50), nullable=False, unique=True)
    pass_hash : Mapped[str] = mapped_column(String(255), nullable=False)
    DoB : Mapped[datetime.date] = mapped_column(Date, nullable=False)
    main_number : Mapped[str] = mapped_column(String(13), nullable=False)
    home_number : Mapped[str | None] = mapped_column(String(13), nullable=False, default='None')

    # --------------------------------------------------------- #

class Roles(Base):
    __tablename__ : str = "roles"
    __additions__ : dict = {
       0 : {"name" : "Admin", "min_annual_pay" : 34000.93, "min_week_hours" : 37, "max_week_hours" : 60},
       1 : {"name" : "Doctor", "min_annual_pay" : 59325.93, "min_week_hours" : 40, "max_week_hours" : 60},
       3 : {"name" : "Lead pharmacist", "min_annual_pay" : 54000.00, "min_week_hours" : 37.5, "max_week_hours" : 40},
       4 : {"name" : "Pharmacist", "min_annual_pay" : 55410, "min_week_hours" : 37.5, "max_week_hours" : 42},
       5 : {"name" : "Medicine Counter Assistant", "min_annual_pay" : 20749, "min_week_hours" : 36, "max_week_hours" : 40},
       6 : {"name" : "Finance Manager", "min_annual_pay" : 66651.00, "min_week_hours" : 37, "max_week_hours" : 39},
       7 : {"name" : "Stock Manager", "min_annual_pay" : 52000.00, "min_week_hours" : 40, "max_week_hours" : 45},
    }

    # --------------------------------------------------------- #
    id : Mapped[int] = mapped_column(Integer, primary_key=True, autoincrement=True)
    name : Mapped[str] = mapped_column(String(30), nullable=False, unique=True)
    min_annual_pay : Mapped[float] = mapped_column(Double, nullable=False)
    min_week_hours : Mapped[float] = mapped_column(Float, nullable=False)
    max_week_hours :  Mapped[float] = mapped_column(Float, nullable=False)

    # --------------------------------------------------------- #

class Staffs(Base):
    __tablename__ : str = "staffs"
    __additions__ : dict = {
        0 : {"user_id" : select(Users.id).where(Users.email == os.getenv("admin_john_email")).scalar_subquery(),
             "role_id" : select(Roles.id).where(Roles.name == "Admin").scalar_subquery()
            }
    }

    # --------------------------------------------------------- #
    user_id : Mapped[int] = mapped_column(ForeignKey("users.id"), nullable=False, primary_key=True, unique=True)
    role_id : Mapped[int] = mapped_column(ForeignKey("roles.id"), nullable=False, primary_key=True)

    user : Mapped["Users"] = relationship()
    role : Mapped["Roles"] = relationship()
    # --------------------------------------------------------- #