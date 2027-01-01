"""
Logging
-------

A dedicated app logger built on fastapi-struclog, structlog & logging to define Logging models and a centralized logger
Implements the necessities for custom logging sequences.
"""

# ------------------------------------------------------------- #
# 1. Module Import
# ------------------------------------------------------------- #

import datetime
from enum import Enum
from abc import ABCMeta, abstractmethod
from dataclasses import dataclass
from typing import Optional
from sqlalchemy import Integer, ForeignKey, String, DateTime, func, Text, Enum as SAEnum, Boolean
from sqlalchemy.orm import Mapped, mapped_column
from sqlalchemy.ext.asyncio import AsyncSession

from fastapi import Request
from .db import Base, async_session
# ------------------------------------------------------------- #
# 1. Core : Logging base
# ------------------------------------------------------------- # 
class Loggers(metaclass=ABCMeta):

    @classmethod
    @abstractmethod
    def log(self, session : AsyncSession, auth_payload : dict, req : Optional[Request]) -> None:
        ...

# ------------------------------------------------------------- #
# 2. Core : Logging Models
# ------------------------------------------------------------- # 

class ActionType(Enum):
    create : str = "create"
    read : str = "read"
    update : str = "update"
    delete : str = "delete"

class AuditLog(Base):
    """ When used on an endpoint, logs the user & action performed, who did what and where """

    __tablename__ = "auditlogs"
    
    id : Mapped[int] = mapped_column(Integer, primary_key=True, autoincrement=True)
    user_id : Mapped[int] = mapped_column(ForeignKey("users.id"), nullable=False)
    action : Mapped[ActionType] = mapped_column(SAEnum(ActionType), nullable=False)
    timestamp : Mapped[datetime.datetime] = mapped_column(DateTime(timezone=True), server_default=func.now(), index=True)
    location : Mapped[str] = mapped_column(String(255), nullable=False)
    details : Mapped[Text] = mapped_column(Text, nullable=False)

class AuthLog(Base):
    """ When used on an endpoint, logs the authenticated user & info """

    __tablename__ = "authlogs"

    id : Mapped[int] = mapped_column(Integer, primary_key=True, autoincrement=True)
    user_id : Mapped[int] = mapped_column(ForeignKey("users.id"), nullable=False)
    event: Mapped[str] = mapped_column(String(30), nullable=False)
    success: Mapped[bool] = mapped_column(Boolean, nullable=False)
    client_address: Mapped[str | None] = mapped_column(String(45))
    timestamp: Mapped[datetime.datetime] = mapped_column(
        DateTime(timezone=True), server_default=func.now(), index=True
    )

# ------------------------------------------------------------- #
# 3. Core : Logging Access
# ------------------------------------------------------------- #   
@dataclass
class ActionLogger(Loggers):

    action : ActionType
    details : str | None = "No Details"

    # override
    def log(self, session : AsyncSession, auth_payload : dict, req : Optional[Request]):
        values : dict = {
            "user_id" : auth_payload.get("id"),
            "action" : self.action,
            "location" : req.url.path,
            "details" : self.details
        }
        
        session.add(AuditLog(**values))

@dataclass
class AuthLogger(Loggers):

    event : str
    success : bool

    # override
    def log(self, session : AsyncSession, auth_payload : dict, req : Optional[Request]):

        session.add(
            AuthLog(
                event=self.event,
                success=self.success,
                user_id=auth_payload.get("id"),
                client_address=":".join(map(str, req.client._asdict().values())),
            )
        )