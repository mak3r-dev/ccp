"""
User Service
------------

A dedicated app module to handle base user related requests & More
"""
from ..app.backend import Service, Response, Endpoint, MCARole, RequestModel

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
    
    @Endpoint("test", roles=[MCARole])
    async def test_endpoint(body : TestModel, response : Response):
        print("yay")
        return response