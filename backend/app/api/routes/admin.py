from fastapi import APIRouter, Depends, HTTPException, status, Query
from sqlalchemy.ext.asyncio import AsyncSession
from sqlalchemy.future import select
from sqlalchemy import func, desc
from app.db.database import get_db
from app.models.schemas import AdminStatsResponse, AuditLogResponse
from app.models.user import User
from app.models.url_analysis import URLAnalysis, DomainAnalysis, AuditLog
from app.api.middleware.auth import get_admin_user
from datetime import datetime, timedelta

router = APIRouter(prefix="/api/admin", tags=["admin"])


@router.get("/stats", response_model=AdminStatsResponse)
async def get_admin_stats(
    current_user = Depends(get_admin_user),
    db: AsyncSession = Depends(get_db)
):
    # Total users
    users_result = await db.execute(select(func.count(User.id)))
    total_users = users_result.scalar() or 0

    # Total analyses
    analyses_result = await db.execute(select(func.count(URLAnalysis.id)))
    total_analyses = analyses_result.scalar() or 0

    # Total domains
    domains_result = await db.execute(select(func.count(DomainAnalysis.id)))
    total_domains = domains_result.scalar() or 0

    # Analyses last 24h
    yesterday = datetime.utcnow() - timedelta(days=1)
    recent_result = await db.execute(
        select(func.count(URLAnalysis.id)).where(URLAnalysis.created_at >= yesterday)
    )
    analyses_24h = recent_result.scalar() or 0

    # Active users (last 24h)
    active_result = await db.execute(
        select(func.count(func.distinct(URLAnalysis.user_id))).where(
            URLAnalysis.created_at >= yesterday
        )
    )
    active_users = active_result.scalar() or 0

    # Top domains
    top_domains_result = await db.execute(
        select(
            DomainAnalysis.domain,
            DomainAnalysis.request_count
        ).order_by(desc(DomainAnalysis.request_count)).limit(10)
    )
    top_domains = [
        {"domain": row[0], "count": row[1]}
        for row in top_domains_result.all()
    ]

    return AdminStatsResponse(
        total_users=total_users,
        total_analyses=total_analyses,
        total_domains=total_domains,
        analyses_last_24h=analyses_24h,
        active_users=active_users,
        top_domains=top_domains
    )


@router.get("/users", response_model=list[dict])
async def list_users(
    skip: int = Query(0, ge=0),
    limit: int = Query(50, ge=1, le=100),
    current_user = Depends(get_admin_user),
    db: AsyncSession = Depends(get_db)
):
    result = await db.execute(
        select(User).offset(skip).limit(limit)
    )
    users = result.scalars().all()

    return [
        {
            "id": u.id,
            "email": u.email,
            "username": u.username,
            "is_active": u.is_active,
            "is_admin": u.is_admin,
            "created_at": u.created_at
        }
        for u in users
    ]


@router.delete("/users/{user_id}", status_code=status.HTTP_204_NO_CONTENT)
async def delete_user(
    user_id: str,
    current_user = Depends(get_admin_user),
    db: AsyncSession = Depends(get_db)
):
    if user_id == current_user.id:
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail="Cannot delete your own account"
        )

    result = await db.execute(select(User).where(User.id == user_id))
    user = result.scalar_one_or_none()

    if not user:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="User not found"
        )

    await db.delete(user)
    await db.commit()


@router.get("/logs", response_model=list[AuditLogResponse])
async def get_audit_logs(
    skip: int = Query(0, ge=0),
    limit: int = Query(100, ge=1, le=500),
    user_id: str = Query(None),
    current_user = Depends(get_admin_user),
    db: AsyncSession = Depends(get_db)
):
    query = select(AuditLog)

    if user_id:
        query = query.where(AuditLog.user_id == user_id)

    query = query.order_by(desc(AuditLog.created_at)).offset(skip).limit(limit)

    result = await db.execute(query)
    logs = result.scalars().all()

    return [AuditLogResponse.from_orm(log) for log in logs]


@router.get("/domains", response_model=list[dict])
async def get_top_domains(
    limit: int = Query(20, ge=1, le=100),
    current_user = Depends(get_admin_user),
    db: AsyncSession = Depends(get_db)
):
    result = await db.execute(
        select(
            DomainAnalysis.domain,
            DomainAnalysis.request_count,
            DomainAnalysis.last_analyzed
        ).order_by(desc(DomainAnalysis.request_count)).limit(limit)
    )

    return [
        {
            "domain": row[0],
            "request_count": row[1],
            "last_analyzed": row[2]
        }
        for row in result.all()
    ]
