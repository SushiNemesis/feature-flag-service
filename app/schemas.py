from pydantic import BaseModel, ConfigDict, Field

class UserCreate(BaseModel):
    username : str
    password : str
    signup_code : str
    
class UserResponse(BaseModel):
    id : int
    username : str
    model_config = ConfigDict(from_attributes = True)

class Token(BaseModel):
    access_token : str
    token_type : str

class FlagCreate(BaseModel):
    name : str
    description : str | None = None
    enabled : bool = False
    rollout_percent : int = Field(default = 0, ge=0,le=100)

class FlagUpdate(BaseModel):
    name : str | None = None
    description : str | None = None
    enabled : bool | None = None
    rollout_percent : int | None = Field(default = None, ge=0,le=100)

class FlagResponse(BaseModel):
    id : int
    name : str
    description : str | None
    enabled : bool
    rollout_percent : int
    model_config = ConfigDict(from_attributes = True)

class EvaluateResponse(BaseModel):
    enabled : bool
    