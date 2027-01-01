"""
Back End Functionality
-----------------------

Implements necessary interfaces for Endpoint & Service Definition
A module primarily for the backend dependency
"""

# ------------------------------------------------------------- #
# 1. Module Import
# ------------------------------------------------------------- #
import inspect, datetime, jwt, os, asyncio

from .logging import Loggers, AuthLogger
from .db import async_session
from sqlalchemy.ext.asyncio import AsyncSession

from abc import ABCMeta, abstractmethod
from fastapi import Request
from pydantic import BaseModel, ConfigDict, ValidationError
from typing import get_type_hints, NamedTuple, Callable, Self, ClassVar
# ------------------------------------------------------------- #
# 1. Core : Definitions
# ------------------------------------------------------------- #  
class Roles(metaclass=ABCMeta):
    @abstractmethod
    def verify(payload : dict) -> bool: pass

# ------------------------------------------------------------- #
# 2. Core : Authentication
# ------------------------------------------------------------- #  
class EndpointAuth(NamedTuple):
    success : bool 
    event : str = None
    response : Response = None
    payload : dict = None

class Auth:
    access_expiry : ClassVar[int] = 0.01
    refresh_expiry : ClassVar[int] = 0.3

    @classmethod
    def create_token(cls, payload : dict, expiry_in_minutes : int = refresh_expiry) -> str:

        payload |= {
            'iat': datetime.datetime.now(),
            'exp': datetime.datetime.now() + (datetime.timedelta(minutes=expiry_in_minutes))
        }
        
        key : str = os.getenv("jwt_auth_key")
        token : str = jwt.encode(payload=payload, key=key, algorithm="HS256")

        return token

    @classmethod
    def verify_token(cls, token : str) -> EndpointAuth:

        try: 
            key : str = os.getenv("jwt_auth_key")
            decoded_payload : dict = jwt.decode(token, key=key, algorithms="HS256")
            return EndpointAuth(payload=decoded_payload, success=True)
        except jwt.ExpiredSignatureError:
            return EndpointAuth(success=False)    
        except jwt.InvalidTokenError:
            return EndpointAuth(success=False)
        except Exception:
            return EndpointAuth(success=False)        

    @classmethod
    def authenticate(cls, model : CookiesModel, response : Response, req : Request) -> EndpointAuth:

        # check coookies
        if (not model.access_token) and (not model.refresh_token):
            response.errors["authentication_error"] = "Invalid Server Request Definition"
            return EndpointAuth(event="No Tokens", success=False, response=response)
        
        # validate access token
        Aresult : EndpointAuth = Auth.verify_token(model.access_token)
        if Aresult.success: 
            return EndpointAuth(event="Access Token Validated", success=True, response=response, payload=Aresult.payload)

        # validate refresh token
        Rresult : EndpointAuth = Auth.verify_token(model.refresh_token)
        if Rresult.success:
            response.hooks["cookies"]["access_token"] = Auth.create_token(
                payload=Rresult.payload, 
                expiry_in_minutes=Auth.access_expiry
            )

            return EndpointAuth(event="Refresh Token Validated", success=True, response=response, payload=Rresult.payload)  

        # invalid tokens
        response.hooks["auth_required"] = True  
        return EndpointAuth(event="Invalid Tokens", success=False, response=response)  

# ------------------------------------------------------------- #
# 3. Core : Endpoints
# ------------------------------------------------------------- #  
class CookiesModel(BaseModel):
    model_config = ConfigDict(extra="forbid")

    access_token : str | None
    refresh_token : str | None 

class Response(NamedTuple):
    entries : dict[str, str]
    targets : dict[str, str]
    errors : dict[str, str]
    hooks : dict[str, object]

class Endpoint:
    __slots__ = ("id", "roles", "handler", "model_validator", "auth", "loggers")
    
    def __init__(self, identifier : str, roles : list[Roles] = [], loggers : Loggers = [], auth : bool = True) -> None:

        self.id : str = identifier
        self.auth : bool = auth
        self.roles : list[Roles] = roles
        self.loggers : list[Loggers] = loggers

        self.handler : function = None
        self.model_validator : type[BaseModel] = None
        
    def __call__(self, func : Callable) -> Self:

        # ------------------------------------------ #
        params = list(inspect.signature(func).parameters)
        hints = get_type_hints(func)
        assert len(params) == 3, "Invalid 'Endpoint' handler signature"

        body_type = hints.get(params[0])
        response_type = hints.get(params[1])
        session = hints.get(params[2])

        assert isinstance(body_type, type) and issubclass(body_type, BaseModel), "First param must be a BaseModel subclass"
        assert isinstance(response_type, type) and issubclass(response_type, Response), "Second param must be a Response"
        assert issubclass(session, AsyncSession), "Third param must be an AsynSession"

        # ------------------------------------------ #
        self.handler = func
        self.model_validator = get_type_hints(func)[params[0]]
        return self

    async def resolve(self, body : dict, req : Request) -> Response:
        response : Response = Response(**body)

        # 1. Authenticate
        # ------------------------------------------ #
        try:

            # Data validation
            model = self.model_validator.model_validate(body["entries"])
            cookies_model = CookiesModel.model_validate(body["hooks"]["cookies"])

            # Auth sequence
            if self.auth: 
                AuthResult : EndpointAuth = Auth.authenticate(cookies_model, response, req=req)    
                if not AuthResult.success: 
                    return response

                # Log Authentication
                logger : AuthLogger = AuthLogger(event=AuthResult.event, success=True)
                try:
                    async with async_session() as session, session.begin():
                        logger.log(session, AuthResult.payload, req=req)
                        await session.commit()

                except Exception:
                   print("Auth Log failed")
                
        except ValidationError as e:
            response.errors["Invalid_request_def"] = "Invalid Server Request Definition"
            return response

        # 2. Functionality Validation
        # ------------------------------------------ #       
        if self.auth: 
            payload : dict = AuthResult.payload
    
            for role in self.roles:
                valid : bool = role.verify(payload)
                if not valid:
                    response.errors["validation_error"] = "404 Unauthorized"
                    return response

        # 3. Resolve Handler & Log
        # ------------------------------------------ #       
        async with async_session() as session:
            await self.handler(model, response, session)

            # 1. Log Actions
            # ------------------------------------------ # 
            for logger in self.loggers:
                logger.log(session, payload, req=req)

            await session.commit()
        return response

# ------------------------------------------------------------- #
# 4. Core : Services
# ------------------------------------------------------------- #
class RequestModel(BaseModel):
    model_config = ConfigDict(extra="forbid")

class EmptyModel(RequestModel): pass

class Service():
    service_name : str
    endpoints: dict[str, Endpoint] = {}

    def __init_subclass__(cls, **kwargs):
        super().__init_subclass__(**kwargs)
        assert cls.service_name, f"No '{cls.__name__}.service_name' defined"
        
        for key, obj in cls.__dict__.items():
            if not isinstance(obj, Endpoint):
                continue  
            
            endP : Endpoint = obj    
            Service.endpoints[f"{cls.service_name}/{endP.id}"] = endP

# ------------------------------------------------------------- #
# 5. Core : Utils Definition
# ------------------------------------------------------------- #  
class AdminRole(Roles):

    # override
    def verify(payload : dict) -> bool:
        return True