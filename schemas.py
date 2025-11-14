from pydantic import BaseModel, EmailStr, Field, ConfigDict

# ---------- users ----------
class UserCreate(BaseModel):
    username: str = Field(..., min_length=3, max_length=40)
    email: EmailStr
    password: str = Field(..., min_length=6, max_length=128)

class UserLogin(BaseModel):
    email: EmailStr
    password: str

class UserOut(BaseModel):
    id: int
    username: str
    email: EmailStr
    role: str
    model_config = ConfigDict(from_attributes=True)

class TokenOut(BaseModel):
    access_token: str
    refresh_token: str
    token_type: str = "bearer"

# ---------- students ----------
class StudentCreate(BaseModel):
    name: str = Field(..., min_length=3, max_length=50)
    dept: str = Field(..., min_length=2, max_length=30)
    fees: float = Field(..., gt=0)

class StudentOut(BaseModel):
    id: int
    name: str
    dept: str
    fees: float
    model_config = ConfigDict(from_attributes=True)
