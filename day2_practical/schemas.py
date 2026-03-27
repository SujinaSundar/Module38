from pydantic import BaseModel

class User(BaseModel):
    name :str
    password : str
class TokenResponse(BaseModel):
    access_token: str