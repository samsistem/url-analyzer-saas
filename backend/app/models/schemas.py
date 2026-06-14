from pydantic import BaseModel, EmailStr, HttpUrl
from datetime import datetime
from typing import Optional, List


# User schemas
class UserRegister(BaseModel):
    email: EmailStr
    username: str
    password: str


class UserLogin(BaseModel):
    email: EmailStr
    password: str


class UserBase(BaseModel):
    id: str
    email: str
    username: str
    is_active: bool
    created_at: datetime

    class Config:
        from_attributes = True


class UserResponse(UserBase):
    is_admin: bool


class TokenResponse(BaseModel):
    access_token: str
    refresh_token: str
    token_type: str = "bearer"


class TokenRefresh(BaseModel):
    refresh_token: str


# URL Analysis schemas
class URLResolveRequest(BaseModel):
    url: str


class RedirectStep(BaseModel):
    status_code: int
    url: str
    order: int


class URLAnalysisResponse(BaseModel):
    id: str
    original_url: str
    final_url: str
    status_code: int
    redirect_chain: List[RedirectStep]
    redirect_count: int
    domain: str
    response_time_ms: float
    is_suspicious: bool
    created_at: datetime

    class Config:
        from_attributes = True


class URLAnalysisDetail(URLAnalysisResponse):
    title: Optional[str]
    error_message: Optional[str]


# History schemas
class HistoryFilter(BaseModel):
    skip: int = 0
    limit: int = 50
    domain: Optional[str] = None


class HistoryItem(BaseModel):
    id: str
    original_url: str
    final_url: str
    domain: str
    redirect_count: int
    response_time_ms: float
    created_at: datetime

    class Config:
        from_attributes = True


# Stats schemas
class StatsResponse(BaseModel):
    total_analyses: int
    total_domains: int
    avg_redirect_count: float
    avg_response_time_ms: float
    suspicious_urls: int
    most_analyzed_domains: List[dict]


# Admin schemas
class AdminStatsResponse(BaseModel):
    total_users: int
    total_analyses: int
    total_domains: int
    analyses_last_24h: int
    active_users: int
    top_domains: List[dict]


class AuditLogResponse(BaseModel):
    id: str
    user_id: Optional[str]
    action: str
    resource: str
    ip_address: Optional[str]
    created_at: datetime

    class Config:
        from_attributes = True
