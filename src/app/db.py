"""
Database
--------

An SQLAlchemy backed DB ORM, Implements configuration necessities needed.
A dedicated SQLAlchemy Async implementation

Exports
-------

- Base
- engine
- AsyncSessionlocal
"""
import os

from sqlalchemy.ext.asyncio import create_async_engine, async_sessionmaker, AsyncSession, AsyncEngine
from sqlalchemy.orm import DeclarativeBase

DB_URL = f"mysql+aiosql:// \
            {os.getenv("deb_username", default=None) or 'root'}: \
            {os.getenv("db_password")}@localhost:3306/ \
            {os.getenv("db_main")}"

# ------------------------------------------------------------- #
# 1. Core : SQL Alchemy setup
# ------------------------------------------------------------- #

engine : AsyncEngine = create_async_engine(DB_URL, echo=True)
AsyncSessionLocal : async_sessionmaker = async_sessionmaker(engine, expire_on_commit=False)

# ------------------------------------------------------------- #
# 2. Core : Models setup
# ------------------------------------------------------------- #
class Base(DeclarativeBase): 
    pass

async def db_setup():

    # 1. create tables
    # ------------------------------------------------------------- #
    async with engine.begin() as conn:
        conn.run_sync(Base.metadata.create_all())

    # 2. other test setups
    # ------------------------------------------------------------- #