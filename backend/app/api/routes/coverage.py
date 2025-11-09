from fastapi import APIRouter

from app.schemas.coverage import CoverageResponse, CoverageRequest
from app.services.coverage import coverage_service

router = APIRouter(prefix="/api", tags=["geocoding"])


@router.post("/coverage", response_model=CoverageResponse)
async def get_coverage(request: CoverageRequest):
    """
    Check mobile coverage for a given address.
    """

    result = await coverage_service.check_coverage(address=request.address)
    return result
