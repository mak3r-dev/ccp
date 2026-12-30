"""
Database
--------

An SQLAlchemy backed DB ORM, Implements configuration necessities needed.
A dedicated SQLAlchemy Async implementation
"""
import os

name : str = os.getenv("db_name"); driver : str = "mysql+aiomysql"
username : str = os.getenv("db_username") or 'root'; password : str = os.getenv("db_password")
host : str = "localhost"; port : int = 3306

# ------------------------------------------------------------- #
# 1. Module Imports
# ------------------------------------------------------------- #
from sqlalchemy import URL, text, event
from sqlalchemy.orm import DeclarativeBase
from sqlalchemy.ext.asyncio import (create_async_engine, async_sessionmaker, AsyncEngine)

from typing import ClassVar
# ------------------------------------------------------------- #
# 1. Core : SQL Alchemy Base
# ------------------------------------------------------------- #
class Base(DeclarativeBase): 

    __additions__ : ClassVar[dict]

    def __init_subclass__(cls, *args, **kwargs):
        super().__init_subclass__(*args,**kwargs)

        if not (rows := cls.__dict__.get("__additions__")): 
            return

        @event.listens_for(cls.__table__, "after_create")
        def insert_defaults(table, connection, **kwargs):
            for row in rows.values():
                connection.execute(table.insert().values(row))
        
# ------------------------------------------------------------- #
# 2. Core : SQL Alchemy Setup
# ------------------------------------------------------------- #
async def setup() -> None:
    url = URL.create(driver, username=username, password=password, host=host, port=port)

    # 1. Create DB
    engine = create_async_engine(url)
    async with engine.begin() as conn:
        await conn.execute(text(f"CREATE DATABASE IF NOT EXISTS `{name}`"))

    await engine.dispose()

    # 2. Create tables
    engine = create_async_engine(url.set(database=name))
    async with engine.begin() as conn:
        await conn.run_sync(Base.metadata.create_all)

    await engine.dispose()


url = URL.create(driver, username=username, password=password, host=host, port=port, database=name)
async_engine : AsyncEngine = create_async_engine(url)
async_session = async_sessionmaker(async_engine, expire_on_commit=False)
