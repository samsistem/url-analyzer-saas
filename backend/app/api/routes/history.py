from fastapi import APIRouter, Depends, HTTPException, status, Query
from sqlalchemy.ext.asyncio import AsyncSession
from sqlalchemy.future import select
from sqlalchemy import desc
from app.db.database import get_db
from app.models.schemas import HistoryItem
from app.models.url_analysis import URLAnalysis
from app.api.middleware.auth import get_current_user

router = APIRouter(prefix="/api/history", tags=["history"])


@router.get("", response_model=list[HistoryItem])
async def get_history(
    skip: int = Query(0, ge=0),
    limit: int = Query(50, ge=1, le=100),
    domain: str = Query(None),
    current_user = Depends(get_current_user),
    db: AsyncSession = Depends(get_db)
):
    query = select(URLAnalysis).where(URLAnalysis.user_id == current_user.id)

    if domain:
        query = query.where(URLAnalysis.domain == domain)

    query = query.order_by(desc(URLAnalysis.created_at)).offset(skip).limit(limit)

    result = await db.execute(query)
    analyses = result.scalars().all()

    return [
        HistoryItem(
            id=a.id,
            original_url=a.original_url,
            final_url=a.final_url,
            domain=a.domain,
            redirect_count=a.redirect_count,
            response_time_ms=a.response_time_ms,
            created_at=a.created_at
        )
        for a in analyses
    ]


@router.get("/stats", response_model=dict)
async def get_history_stats(
    current_user = Depends(get_current_user),
    db: AsyncSession = Depends(get_db)
):
    from sqlalchemy import func

    # Total analyses
    total_result = await db.execute(
        select(func.count(URLAnalysis.id)).where(URLAnalysis.user_id == current_user.id)
    )
    total = total_result.scalar() or 0

    # Total unique domains
    domains_result = await db.execute(
        select(func.count(func.distinct(URLAnalysis.domain))).where(
            URLAnalysis.user_id == current_user.id
        )
    )
    total_domains = domains_result.scalar() or 0

    # Average redirect count
    avg_redirects_result = await db.execute(
        select(func.avg(URLAnalysis.redirect_count)).where(
            URLAnalysis.user_id == current_user.id
        )
    )
    avg_redirects = float(avg_redirects_result.scalar() or 0)

    # Average response time
    avg_time_result = await db.execute(
        select(func.avg(URLAnalysis.response_time_ms)).where(
            URLAnalysis.user_id == current_user.id
        )
    )
    avg_time = float(avg_time_result.scalar() or 0)

    return {
        "total_analyses": total,
        "total_domains": total_domains,
        "avg_redirect_count": round(avg_redirects, 2),
        "avg_response_time_ms": round(avg_time, 2)
    }
