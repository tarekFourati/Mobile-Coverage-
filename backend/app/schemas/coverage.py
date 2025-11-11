from typing import List

from pydantic import BaseModel, Field


class CoverageRequest(BaseModel):
    """Request model for multiple address coverage check."""
    addresses: List[str]


class OperatorCoverage(BaseModel):
    """Coverage status for an operator across technologies"""
    tech_2g: bool = Field(default=False, alias="2G")
    tech_3g: bool = Field(default=False, alias="3G")
    tech_4g: bool = Field(default=False, alias="4G")


class AddressCoverage(BaseModel):
    """Coverage response for all operators at a single address"""
    Orange: OperatorCoverage = OperatorCoverage()
    SFR: OperatorCoverage = OperatorCoverage()
    Bouygues: OperatorCoverage = OperatorCoverage()
    Free: OperatorCoverage = OperatorCoverage()


class CoverageResponse(BaseModel):
    """Coverage response for multiple addresses"""
    results: dict[str, AddressCoverage]
