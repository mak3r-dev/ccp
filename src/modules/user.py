"""
User Service
------------

A dedicated app module to handle base user related requests & More
"""
from argon2 import PasswordHasher
from argon2.exceptions import VerifyMismatchError
from sqlalchemy import select
from sqlalchemy.orm import selectinload
from sqlalchemy.ext.asyncio import AsyncSession

from ..app.backend import Service, Response, Endpoint
from ..app.models import Users, Staffs

from ..app._core._backend.db import async_session
from ..app._core._backend.functional import AdminRole, Auth, RequestModel, EmptyModel
# ------------------------------------------------------------- #
# 1. Core : UserService Validation Models
# ------------------------------------------------------------- #
class TestModel(RequestModel):
    username: str
    password: str

# ------------------------------------------------------------- #
# 2. Core : UserService Base
# ------------------------------------------------------------- # 

class UserService(Service):
    service_name = "user"
    
    @Endpoint("login", authenticate=False)
    async def logIn(body : TestModel, response : Response, session : AsyncSession):

        # 1. verify user
        user : Users = await session.scalar(select(Users).where(Users.email == body.username))
        staff : Staffs = await session.scalar(select(Staffs).options(
            selectinload(Staffs.user), selectinload(Staffs.role)
        ).where(Staffs.user_id == user.id))

        if not user or not staff: 
            response.errors["error"] = "Invalid username or password"
            return response

        try:
            PasswordHasher().verify(user.pass_hash, body.password)
        except VerifyMismatchError:
            response.errors["error"] = "Invalid username or password"
            return response

        # 2. create tokens
        payload : dict = {'id' : user.id}
        access_token : str = Auth.create_token(payload, expiry_in_minutes=Auth.access_expiry)
        refresh_token : str = Auth.create_token(payload)

        # 3. set cookies
        response.cookies["access_token"] = access_token
        response.cookies["refresh_token"] = refresh_token

        #4. set target
        response.targets["set_role_page"] = staff.role.name.lower()
        return response

    @Endpoint("signup", validations=[AdminRole])
    async def signUp(body : EmptyModel, response : Response, session : AsyncSession):
        print("Admin Authed Successfully")
        return response