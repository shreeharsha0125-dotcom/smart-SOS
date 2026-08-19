from typing import List, Optional
from pydantic import BaseModel, EmailStr

class VolunteerRegister(BaseModel):
    name: str
    email: EmailStr
    password: str
    phone: str
    latitude: float
    longitude: float
    skills: List[str]

class VolunteerLogin(BaseModel):
    email: EmailStr
    password: str

class VolunteerUpdate(BaseModel):
    volunteer_id: str
    latitude: Optional[float] = None
    longitude: Optional[float] = None
    skills: Optional[List[str]] = None
    is_available: Optional[bool] = None

class VolunteerResponse(BaseModel):
    id: str
    name: str
    email: str
    phone: str
    latitude: float
    longitude: float
    skills: List[str]
    reliability_score: float
    average_rating: float
    is_available: bool

    class Config:
        from_attributes = True