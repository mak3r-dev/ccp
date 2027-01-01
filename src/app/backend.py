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

# Define a service endpoint (Unknown/test)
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

from dotenv import load_dotenv
from pathlib import Path

env_path = Path(f"{Path(__file__).resolve(strict=True).parent.parent.parent}/config/.env")
load_dotenv(env_path)
# ------------------------------------------------------------- #
# 1. Module Imports
# ------------------------------------------------------------- #
import asyncio
from uvicorn import Server, Config
from fastapi import FastAPI, Request

from .models import Users
from ._core._backend.functional import Service, Endpoint, Response
from ._core._backend.db import async_engine, setup

# ------------------------------------------------------------- #
# 1. Core : Back End App Base
# ------------------------------------------------------------- #
class BackEndApp:
    """Back End Orchestration, defines the backend server and Web Interface App.  """

    app : FastAPI = FastAPI()
    server : Server = Server(Config(app, reload=True))

    async def setup(self):
        await setup()
        await async_engine.dispose()

    @app.post("/{service_name}/{action}")
    async def route(self, service_name : str, action : str, body : dict, req : Request):   
        response : Response = Response(**body)
        
        endpoint_str : str = f"{service_name}/{action}"
        
        if endpoint_str not in Service.endpoints:
            response.errors["error"] = "Unknown service or action"
            return response._asdict()

        endpoint : Endpoint = Service.endpoints.get(f"{service_name}/{action}")
        response : Response = await endpoint.resolve(body, req)
        return response._asdict()

    def start(self): 
        asyncio.run(self.setup())
        self.server.run()
