from fastapi import APIRouter, Depends, HTTPException, status
from sqlalchemy.ext.asyncio import AsyncSession
from sqlalchemy.future import select
from app.db.database import get_db
from app.models.schemas import URLResolveRequest, URLAnalysisResponse
from app.models.url_analysis import URLAnalysis, DomainAnalysis
from app.services.url_analyzer import analyzer
from app.utils.validators import validate_url
from app.api.middleware.auth import get_current_user
from datetime import datetime

router = APIRouter(prefix="/api", tags=["urls"])


@router.post("/resolve", response_model=URLAnalysisResponse)
async def resolve_url(
    request: URLResolveRequest,
    current_user = Depends(get_current_user),
    db: AsyncSession = Depends(get_db)
):
    # Validate URL
    is_valid, error_msg = validate_url(request.url)
    if not is_valid:
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail=error_msg
        )

    # Analyze URL
    analysis_result = await analyzer.analyze(request.url)

    # Save to database
    analysis = URLAnalysis(
        user_id=current_user.id,
        original_url=request.url,
        final_url=analysis_result.get("final_url"),
        status_code=analysis_result.get("status_code"),
        redirect_chain=analysis_result.get("redirect_chain", []),
        redirect_count=analysis_result.get("redirect_count", 0),
        title=analysis_result.get("title"),
        domain=analysis_result.get("domain"),
        is_redirect_chain=analysis_result.get("redirect_count", 0) > 0,
        response_time_ms=analysis_result.get("response_time_ms"),
        is_suspicious=analysis_result.get("is_suspicious", False),
        error_message=analysis_result.get("error_message")
    )

    db.add(analysis)

    # Update domain stats
    if analysis.domain:
        domain_result = await db.execute(
            select(DomainAnalysis).where(DomainAnalysis.domain == analysis.domain)
        )
        domain = domain_result.scalar_one_or_none()

        if domain:
            domain.request_count += 1
            domain.last_analyzed = datetime.utcnow()
        else:
            domain = DomainAnalysis(domain=analysis.domain)
            db.add(domain)

    await db.commit()
    await db.refresh(analysis)

    return URLAnalysisResponse(
        id=analysis.id,
        original_url=analysis.original_url,
        final_url=analysis.final_url,
        status_code=analysis.status_code,
        redirect_chain=analysis.redirect_chain,
        redirect_count=analysis.redirect_count,
        domain=analysis.domain,
        response_time_ms=analysis.response_time_ms,
        is_suspicious=analysis.is_suspicious,
        created_at=analysis.created_at
    )


@router.get("/resolve/{analysis_id}", response_model=URLAnalysisResponse)
async def get_analysis(
    analysis_id: str,
    current_user = Depends(get_current_user),
    db: AsyncSession = Depends(get_db)
):
    result = await db.execute(
        select(URLAnalysis).where(
            URLAnalysis.id == analysis_id,
            URLAnalysis.user_id == current_user.id
        )
    )
    analysis = result.scalar_one_or_none()

    if not analysis:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="Analysis not found"
        )

    return URLAnalysisResponse.from_orm(analysis)


@router.delete("/resolve/{analysis_id}", status_code=status.HTTP_204_NO_CONTENT)
async def delete_analysis(
    analysis_id: str,
    current_user = Depends(get_current_user),
    db: AsyncSession = Depends(get_db)
):
    result = await db.execute(
        select(URLAnalysis).where(
            URLAnalysis.id == analysis_id,
            URLAnalysis.user_id == current_user.id
        )
    )
    analysis = result.scalar_one_or_none()

    if not analysis:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="Analysis not found"
        )

    await db.delete(analysis)
    await db.commit()
