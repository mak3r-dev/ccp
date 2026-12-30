"""
Back End Functionality
-----------------------

Implements necessary interfaces for Endpoint & Service Definition
A module primarily for the backend dependency
"""

# ------------------------------------------------------------- #
# 1. Module Import
# ------------------------------------------------------------- #
import inspect, datetime, jwt, os

from .db import async_session
from sqlalchemy.ext.asyncio import AsyncSession

from abc import ABCMeta, abstractmethod
from pydantic import BaseModel, ConfigDict, ValidationError
from typing import get_type_hints, NamedTuple, Callable, Self, ClassVar
# ------------------------------------------------------------- #
# 1. Core : Utils
# ------------------------------------------------------------- #  
class Validator(metaclass=ABCMeta):
    @abstractmethod
    def verify(payload : dict) -> bool: pass

class AuthResult(NamedTuple):
    valid : bool 
    payload : dict = None

class Auth():
    access_expiry : ClassVar[int] = 0.01
    refresh_expiry : ClassVar[int] = 0.1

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
    def verify_token(cls, token : str) -> AuthResult:

        try: 
            key : str = os.getenv("jwt_auth_key")
            decoded_payload : dict = jwt.decode(token, key=key, algorithms="HS256")
            return AuthResult(payload=decoded_payload, valid=True)
        except jwt.ExpiredSignatureError:
            return AuthResult(valid=False)    
        except jwt.InvalidTokenError:
            return AuthResult(valid=False)
        except Exception:
            return AuthResult(valid=False)        

# ------------------------------------------------------------- #
# 2. Core : Endpoints
# ------------------------------------------------------------- #  
class CookiesModel(BaseModel):
    model_config = ConfigDict(extra="forbid")

    access_token : str | None
    refresh_token : str | None 

class Response(NamedTuple):

    cookies : dict[str, str]
    entries : dict[str, str]
    targets : dict[str, str]
    errors : dict[str, str]

class Endpoint:
    __slots__ = ("identifier", "validations", "handler", "model_validator", "authenticate")
    
    def __init__(self, identifier : str, validations : list[Validator] = None, authenticate : bool = True) -> None:

        self.identifier : str = identifier
        self.authenticate : bool = authenticate
        self.validations : list[Validator] = validations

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

    def __validations(self, payload : dict):
        for validator in self.validations:
            valid = validator.verify(payload)
            if not valid: return False

        return True

    def __authenticate(self, model : CookiesModel, response : Response) -> tuple[bool, Response]:

        # 1. check tokens exists
        if not model.access_token and not model.refresh_token:
            response.errors["authentication_error"] = "Invalid Server Request Definition"
            return (False, response)

        # 2. Check token validity
        print(model.access_token) 
        accesst_result : AuthResult = Auth.verify_token(model.access_token)
        if accesst_result.valid: 
            
            validation_successful : bool = self.__validations(accesst_result.payload)
            if not validation_successful:
                response.errors["authentication_error"] = "Validation Failed!"
                return (False, response)

            # successful validation
            return (True, response)

        # invalid access token
        refresht_result : AuthResult = Auth.verify_token(model.refresh_token)
        if refresht_result.valid:
            response.cookies["access_token"] = Auth.create_token(
                payload=refresht_result.payload, 
                expiry_in_minutes=Auth.access_expiry
            )

            validation_successful : bool = self.__validations(refresht_result.payload)
            if not validation_successful:
                return (False, response)

            # successful validation
            return (True, response)

        # invalid refresh token
        print(response.targets)
        if "switch_to_login" in response.targets:
            response.targets["switch_to_login"] = True
        else:
            response.errors["authentication_error"] = "Tokens Expired, please allow auth login redirect."
            
        return (False, response)

    async def resolve(self, body : dict) -> Response:
        response : Response = Response(**body)

        # 1. Validate Model
        # ------------------------------------------ #
        try:
            model = self.model_validator.model_validate(body["entries"])
            cookies_model = CookiesModel.model_validate(body["cookies"])
        except ValidationError as e:
            response.errors["validation_error"] = "Invalid Server Request Definition"
            return response

        # 2. Authenticate
        # ------------------------------------------ # 
        if self.authenticate: 
            successful, response = self.__authenticate(cookies_model, response)   
            if not successful: return response
            
        # 3. Resolve Handler
        # ------------------------------------------ #       
        async with async_session() as session:
            await self.handler(model, response, session)
        return response

# ------------------------------------------------------------- #
# 3. Core : Services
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
            Service.endpoints[f"{cls.service_name}/{endP.identifier}"] = endP

# ------------------------------------------------------------- #
# 4. Core : Utils Definition
# ------------------------------------------------------------- #  
class AdminRole(Validator):

    # override
    def verify(payload : dict) -> bool:
        return True