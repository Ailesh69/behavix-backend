from pydantic import BaseModel , ConfigDict , EmailStr , Field , field_validator
import json
from typing import Optional, Any
from datetime import datetime
import re

#company schema
class CompanyRegister(BaseModel):
    name : str = Field(max_length=100)
    email : EmailStr
    password : str

    @field_validator("password")
    @classmethod
    def validate_password(cls, v):
        if len(v.encode()) > 72:
            raise ValueError("Password must be at most 72 bytes")  # bcrypt ignores the rest
        if len(v) < 8 :
            raise ValueError("Password must be greater than 8 characters")
        if not re.search(r"\d",v):
            raise ValueError("Password must contain at least one number")
        if not re.search(r"[!@#$%^&*(),.?\":{}|<>]", v):
            raise ValueError("Password must have at least one special character")
        return v

    @field_validator("name")
    @classmethod
    def validate_name(cls, v):
        if not v.strip():
            raise ValueError("Company name cannot be empty")
        return v.strip()

class CompanyLogin(BaseModel):
    email: EmailStr
    password: str = Field(max_length=200)

class CompanyResponse(BaseModel):
    id: int
    name: str
    email: str
    api_key: str
    created_at: datetime
    model_config = ConfigDict(from_attributes=True)

class Token(BaseModel):
    access_token: str
    token_type: str

#Event schema
class EventCreate(BaseModel):
    event_type: str
    page_url: Optional[str] = Field(None, max_length=2048)
    button_id: Optional[str] = Field(None, max_length=200)
    feature_name: Optional[str] = Field(None, max_length=200)
    user_id: Optional[str] = Field(None, max_length=200)
    ip_address: Optional[str] = Field(None, max_length=45)
    metadata: Optional[Any] = None

    @field_validator("metadata")
    @classmethod
    def validate_metadata_size(cls, v):
        if v is not None and len(json.dumps(v)) > 4096:
            raise ValueError("metadata must be at most 4 KB as JSON")
        return v

    @field_validator("event_type")
    @classmethod
    def validate_event_type(cls, v):
        allowed = ["page_visit", "button_click", "signup", "feature_usage"]
        if v not in allowed:
            raise ValueError(f"event_type must be one of {allowed}")
        return v

class EventResponse(BaseModel):
    id: int
    event_type: str
    page_url: Optional[str]
    button_id: Optional[str]
    feature_name: Optional[str]
    user_id: Optional[str]
    ip_address: Optional[str]
    timestamp: datetime
    model_config = ConfigDict(from_attributes=True)
