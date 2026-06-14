from sqlalchemy import Column, String, DateTime, Integer, JSON, ForeignKey, Float
from sqlalchemy.ext.declarative import declarative_base
from datetime import datetime
from uuid import uuid4

Base = declarative_base()


class URLAnalysis(Base):
    __tablename__ = "url_analyses"

    id = Column(String, primary_key=True, default=lambda: str(uuid4()))
    user_id = Column(String, ForeignKey("users.id"), nullable=False, index=True)
    original_url = Column(String, nullable=False)
    final_url = Column(String, nullable=True)

    # Analysis details
    status_code = Column(Integer, nullable=True)
    redirect_chain = Column(JSON, default=[])
    redirect_count = Column(Integer, default=0)

    # Metadata
    title = Column(String, nullable=True)
    domain = Column(String, nullable=True, index=True)
    is_redirect_chain = Column(bool, default=False)

    # Timing
    response_time_ms = Column(Float, nullable=True)
    created_at = Column(DateTime, default=datetime.utcnow, index=True)

    # Security
    is_suspicious = Column(bool, default=False)
    error_message = Column(String, nullable=True)


class DomainAnalysis(Base):
    __tablename__ = "domain_analyses"

    id = Column(String, primary_key=True, default=lambda: str(uuid4()))
    domain = Column(String, unique=True, index=True, nullable=False)
    request_count = Column(Integer, default=1)
    last_analyzed = Column(DateTime, default=datetime.utcnow, onupdate=datetime.utcnow)
    created_at = Column(DateTime, default=datetime.utcnow)


class AuditLog(Base):
    __tablename__ = "audit_logs"

    id = Column(String, primary_key=True, default=lambda: str(uuid4()))
    user_id = Column(String, ForeignKey("users.id"), nullable=True, index=True)
    action = Column(String, nullable=False)
    resource = Column(String, nullable=False)
    details = Column(JSON, default={})
    ip_address = Column(String, nullable=True)
    created_at = Column(DateTime, default=datetime.utcnow, index=True)
