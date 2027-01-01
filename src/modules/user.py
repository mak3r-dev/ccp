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

from ..app._core._backend.functional import AdminRole, Auth, RequestModel, EmptyModel
from ..app._core._backend.logging import ActionLogger, ActionType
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
    
    @Endpoint("login", auth=False)
    async def logIn(body : TestModel, response : Response, session : AsyncSession):

        # 1. verify user
        try:
            user : Users = await session.scalar(select(Users).where(Users.email == body.username))
            PasswordHasher().verify(user.pass_hash, body.password)
        except  Exception as e:
            response.errors["error"] = "Invalid username or password"
            return response

        # get staff
        staff : Staffs = await session.scalar(select(Staffs).options(
            selectinload(Staffs.user), selectinload(Staffs.role)
        ).where(Staffs.user_id == user.id))

        # 2. create tokens
        payload : dict = {'id' : user.id}
        access_token : str = Auth.create_token(payload, expiry_in_minutes=Auth.access_expiry)
        refresh_token : str = Auth.create_token(payload)

        # 3. set cookies
        response.hooks["cookies"]["access_token"] = access_token
        response.hooks["cookies"]["refresh_token"] = refresh_token

        # 4. set target
        response.targets["set_role_page"] = staff.role.name.lower()
        return response

    @Endpoint("signup", roles=[AdminRole], loggers=[ActionLogger(action=ActionType.create)])
    async def signUp(body : EmptyModel, response : Response, session : AsyncSession):
        print("Admin Authed Successfully")
        return response