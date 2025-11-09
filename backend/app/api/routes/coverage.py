from fastapi import APIRouter

from app.schemas.coverage import CoverageResponse, CoverageRequest
from app.services.coverage import coverage_service

router = APIRouter(prefix="/api", tags=["geocoding"])


@router.post("/coverage", response_model=CoverageResponse)
async def get_coverage(request: CoverageRequest):
    """
    Convert a list of addresses to Lambert93 coordinates.

    Individual addresses that fail will have success=False with an error message.
    """

    result = await coverage_service.check_coverage(address=request.address)
    return result