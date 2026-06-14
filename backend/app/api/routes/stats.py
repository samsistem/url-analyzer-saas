from fastapi import APIRouter, Depends
from sqlalchemy.ext.asyncio import AsyncSession
from sqlalchemy.future import select
from sqlalchemy import func, desc
from app.db.database import get_db
from app.models.schemas import StatsResponse
from app.models.url_analysis import URLAnalysis, DomainAnalysis
from app.api.middleware.auth import get_current_user

router = APIRouter(prefix="/api/stats", tags=["stats"])


@router.get("", response_model=StatsResponse)
async def get_stats(
    current_user = Depends(get_current_user),
    db: AsyncSession = Depends(get_db)
):
    # Total analyses
    total_result = await db.execute(
        select(func.count(URLAnalysis.id)).where(URLAnalysis.user_id == current_user.id)
    )
    total_analyses = total_result.scalar() or 0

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

    # Suspicious URLs
    suspicious_result = await db.execute(
        select(func.count(URLAnalysis.id)).where(
            URLAnalysis.user_id == current_user.id,
            URLAnalysis.is_suspicious == True
        )
    )
    suspicious = suspicious_result.scalar() or 0

    # Top domains
    top_domains_result = await db.execute(
        select(
            URLAnalysis.domain,
            func.count(URLAnalysis.id).label("count")
        ).where(
            URLAnalysis.user_id == current_user.id
        ).group_by(URLAnalysis.domain).order_by(desc("count")).limit(10)
    )
    top_domains = [
        {"domain": row[0], "count": row[1]}
        for row in top_domains_result.all()
    ]

    return StatsResponse(
        total_analyses=total_analyses,
        total_domains=total_domains,
        avg_redirect_count=round(avg_redirects, 2),
        avg_response_time_ms=round(avg_time, 2),
        suspicious_urls=suspicious,
        most_analyzed_domains=top_domains
    )
