"""
Back End App
---

The main entry point to the back end applicaion
A core.backend module that implements ths application management interfaces, in conjuction with other core modules.

Defines Service & Endpoint interfaces. A base application endpoint is defined using Service & endpoint

Example
-------

```
from backend import BackEndApp, Service, Endpoint

class Unknown(Service):
    @Endpoint("test")
    async def test_endpoint(entry : PydanticModel, response : Response) -> Response:
       pass
       
if __name__ == "__main__":
    app = BackEndApp()
    app.start()
```

Notes
-----

- Each endpoint is defines as a coroutine and / or a generator
- Endpoints can be modified for customary evaluation
- MUST define a pydantic validation model as well as a Response param
"""

import inspect

from .__core.registry import Registry
from ..modules.core import RoleValidator, MCARole

from pydantic import BaseModel, ValidationError, ConfigDict
from uvicorn import Server, Config
from fastapi import FastAPI

from typing import get_type_hints, NamedTuple, Callable, Self, Protocol
# ------------------------------------------------------------- #
# 1. Core : BackEndApp Base
# ------------------------------------------------------------- #
class BAppProt(Protocol):
    def post() : pass

class BServerProt(Protocol):
    def run() : pass

class RequestModel(BaseModel):
    model_config = ConfigDict(extra="forbid")

class Response(NamedTuple):

    cookies : dict[str, str]
    entries : dict[str, str]
    targets : dict[str, str]
    errors : dict[str, str]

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
            
class Endpoint:
    __slots__ = ("identifier", "roles", "handler", "validator")
    
    def __init__(self, identifier : str, roles : list[RoleValidator] = None) -> None:

        self.identifier : str = identifier
        self.roles : list[RoleValidator] = roles
        self.handler : function = None
        self.validator : type[BaseModel] = None

    def __call__(self, func : Callable) -> Self:

        # ------------------------------------------ #
        sig : dict = inspect.signature(func)
        assert len(sig) == 2, f"Invalid 'Endpoint' handler signature"

        params : list = list(sig.values())
        assert params[0] is BaseModel and params[1] is Response, f"Invalid Endpoint handler param definition"

        # ------------------------------------------ #
        self.handler = func
        self.validator = get_type_hints(func)["body"]
        return self

    async def resolve(self, body : dict) -> Response:
        response : Response = Response(**body)

        # 1. Validate Model
        # ------------------------------------------ #
        try:
            model = self.validator.model_validate(body["entries"])
        except ValidationError as e:
            response.errors["validation_error"] = "Invalid Server Request Definition"
            return response

        # 2. Authenticate
        # ------------------------------------------ #        
        # NotImplemented

        # 3. Resolve Handler
        # ------------------------------------------ #       
        result = await self.handler(model, response)
        return response
   
# ------------------------------------------------------------- #
# 2. Core : BackEndApp Base
# ------------------------------------------------------------- #
class BackEndApp:
    """Back End Orchestration, defines the backend server and Web Interface App.  """

    app : FastAPI = FastAPI()
    server : Server = Server(Config(app, reload=True))

    def start(self): 
        self.server.run()

    @app.post("/{service_name}/{action}")
    async def route(self, service_name : str, action : str, body : dict):   
        response : Response = Response(**body)
        
        endpoint_str : str = f"{service_name}/{action}"
        
        if endpoint_str not in Service.endpoints:
            response.errors["error"] = "Unknown service or action"
            return response._asdict()

        endpoint : Endpoint = Service.endpoints.get(f"{service_name}/{action}")
        response : Response = await endpoint.resolve(body)
        return response._asdict()
