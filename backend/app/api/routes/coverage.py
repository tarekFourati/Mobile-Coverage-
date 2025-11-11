import asyncio
from typing import Any

from fastapi import APIRouter

from app.schemas.coverage import CoverageResponse, CoverageRequest, AddressCoverage
from app.services.coverage import coverage_service

router = APIRouter(prefix="/api", tags=["Mobile Coverage"])


@router.get("/coverage", response_model=AddressCoverage)
async def get_coverage_single_address(address: str) -> Any:
    """
    Check mobile coverage for a single address.
    """
    result = await coverage_service.check_coverage(address=address)
    return result


@router.post("/coverage", response_model=CoverageResponse)
async def get_coverage_multiple_addresses(request: CoverageRequest) -> Any:
    """
    Check mobile coverage concurrently for multiple addresses.
    """
    tasks = [coverage_service.check_coverage(address) for address in request.addresses]
    results = await asyncio.gather(*tasks)
    return {"results": dict(zip(request.addresses, results))}
