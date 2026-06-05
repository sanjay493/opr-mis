from pydantic import BaseModel, EmailStr, Field
from typing import Optional, List
from datetime import datetime

# --- User Schemas ---
class UserBase(BaseModel):
    username: str = Field(..., min_length=3, max_length=50)
    email: EmailStr
    role: str = Field("viewer", pattern="^(administrator|editor|viewer)$")

class UserCreate(UserBase):
    password: str = Field(..., min_length=8, max_length=128)

class UserResponse(UserBase):
    id: int
    
    class Config:
        from_attributes = True

class UserLogin(BaseModel):
    username: str
    password: str

# --- Token Schemas ---
class Token(BaseModel):
    access_token: str
    token_type: str
    role: str
    username: str

class TokenData(BaseModel):
    username: Optional[str] = None
    role: Optional[str] = None

# --- Production Summary Schemas ---
class ProductionSummaryBase(BaseModel):
    report_month: str
    item_name: str
    month_app: Optional[float] = None
    month_actual: Optional[float] = None
    month_fulfillment: Optional[float] = None
    month_cply: Optional[float] = None
    month_growth: Optional[float] = None
    ytd_app: Optional[float] = None
    ytd_actual: Optional[float] = None
    ytd_fulfillment: Optional[float] = None
    ytd_cply: Optional[float] = None
    ytd_growth: Optional[float] = None

class ProductionSummaryResponse(ProductionSummaryBase):
    id: int

    class Config:
        from_attributes = True

# --- Plant Production Schemas ---
class PlantProductionBase(BaseModel):
    report_month: str
    plant_name: str
    item_name: str
    month_plan: Optional[float] = None
    month_actual: Optional[float] = None
    month_fulfillment: Optional[float] = None
    month_cply: Optional[float] = None
    month_growth: Optional[float] = None
    ytd_plan: Optional[float] = None
    ytd_actual: Optional[float] = None
    ytd_fulfillment: Optional[float] = None
    ytd_cply: Optional[float] = None
    ytd_growth: Optional[float] = None

class PlantProductionResponse(PlantProductionBase):
    id: int

    class Config:
        from_attributes = True

# --- Techno-Economic Parameter Schemas ---
class TechnoEconomicParameterBase(BaseModel):
    report_month: str
    plant_name: str
    parameter_name: str
    unit: str
    month_actual: Optional[float] = None
    ytd_actual: Optional[float] = None
    ytd_cply: Optional[float] = None

# --- Techno-Economic Parameter Response ---
class TechnoEconomicParameterResponse(TechnoEconomicParameterBase):
    id: int

    class Config:
        from_attributes = True

# --- Plant Production Target Schemas ---
class PlantProductionTargetBase(BaseModel):
    report_month: str
    plant_name: str
    item_name: str
    month_plan: Optional[float] = None

class PlantProductionTargetResponse(PlantProductionTargetBase):
    id: int

    class Config:
        from_attributes = True

# --- Upload Audit Schemas ---
class UploadedFileResponse(BaseModel):
    id: int
    filename: str
    file_type: str
    uploaded_at: datetime
    uploaded_by: str
    status: str
    error_message: Optional[str] = None

    class Config:
        from_attributes = True
