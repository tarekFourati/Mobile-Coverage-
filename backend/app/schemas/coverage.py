from pydantic import BaseModel, Field

class CoverageRequest(BaseModel):
    address: str


class OperatorCoverage(BaseModel):
    """Coverage status for an operator across technologies"""
    tech_2g: bool = Field(default=False, alias="2G")
    tech_3g: bool = Field(default=False, alias="3G")
    tech_4g: bool = Field(default=False, alias="4G")


class CoverageResponse(BaseModel):
    """Coverage response for all operators"""
    Orange: OperatorCoverage = Field(default_factory=OperatorCoverage)
    SFR: OperatorCoverage = Field(default_factory=OperatorCoverage)
    Bouygues: OperatorCoverage = Field(default_factory=OperatorCoverage)
    Free: OperatorCoverage = Field(default_factory=OperatorCoverage)