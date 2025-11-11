from collections import defaultdict
from pathlib import Path

import httpx
import pandas as pd
import pyproj
from fastapi import HTTPException
from sklearn.neighbors import KDTree

from app.core.logger import logger


class CoverageService:
    resource_file = "resources/2018_01_Sites_mobiles_2G_3G_4G_France_metropolitaine_L93_ver2.csv"
    COVERAGE_RADIUS = {
        "2G": 30000,
        "3G": 5000,
        "4G": 10000,
    }
    SCORE_THRESHOLD = 0.9
    API_URL = "https://api-adresse.data.gouv.fr/search/"

    def __init__(self):

        self.kdtrees = {}
        self.towers = {}
        self.lambert = pyproj.Proj(
            '+proj=lcc +lat_1=49 +lat_2=44 +lat_0=46.5 +lon_0=3 +x_0=700000'
            ' +y_0=6600000 +ellps=GRS80 +towgs84=0,0,0,0,0,0,0 +units=m +no_defs')
        self.wgs84 = pyproj.Proj('+proj=longlat +ellps=WGS84 +datum=WGS84 +no_defs')
        self.transformer = pyproj.Transformer.from_proj(self.wgs84, self.lambert, always_xy=True)

    def load_towers(self, ):
        """Load tower data and build KD-trees"""

        csv_path = str(Path(__file__).parent.parent / self.resource_file)
        logger.info(f"Loading towers from {csv_path}")
        df = pd.read_csv(csv_path)

        # build a KD-tree per technology
        for tech in ["2G", "3G", "4G"]:
            towers = df[df[tech] == 1].copy().reset_index(drop=True)
            coords = towers[['x', 'y']].values
            kdtree = KDTree(coords)
            self.kdtrees[tech] = kdtree
            self.towers[tech] = towers
            logger.info(f"  {tech}: {len(towers):,} towers")

    async def check_coverage(self, address: str) -> dict:
        """
        Check coverage at a location for all operators and technologies.

        Args:
            x, y: Lambert93 coordinates

        Returns:
            CoverageResponse with boolean coverage per operator per technology
        """
        x, y = await  self.get_lambert_coordinates(address)
        coverage = defaultdict(dict)

        for tech in ["2G", "3G", "4G"]:
            kdtree = self.kdtrees[tech]
            towers = self.towers[tech]
            radius = self.COVERAGE_RADIUS[tech]
            indices = kdtree.query_radius([[x, y]], r=radius)
            indices = indices[0]

            nearby_towers = towers.iloc[indices].copy()
            operator_counts = nearby_towers['Operateur'].value_counts()
            counts_str = ", ".join(f"{op}: {count}" for op, count in operator_counts.items())
            logger.info(f"Total nearby {tech} towers: {len(nearby_towers)} ({counts_str})")

            for operator in nearby_towers['Operateur'].unique():
                coverage[operator][tech] = True
        return coverage

    async def get_lambert_coordinates(self, address: str) -> tuple:
        """
        Convert an address to Lambert93 coordinates.

        Args:
            address: The address to convert

        Returns:
            lambert93_x, lambert93_y: The coordinates

        """
        async with httpx.AsyncClient() as client:
            try:
                response = await client.get(
                    self.API_URL,
                    params={"q": address, "limit": 1},
                    timeout=10
                )
                response.raise_for_status()
                data = response.json()
            except Exception:
                raise HTTPException(status_code=404, detail=f"Address '{address}' not found")

        if not data.get("features"):
            raise HTTPException(status_code=404, detail=f"Address '{address}' not found")

        feature = data["features"][0]
        if (score := feature['properties']['score']) < self.SCORE_THRESHOLD:
            raise HTTPException(status_code=422, detail=f"Address : '{address}' too ambiguous "
                                                        f"(confidence: {score:.2f}) should be greater than {self.SCORE_THRESHOLD}")

        lon, lat = feature["geometry"]["coordinates"]
        lambert93_x, lambert93_y = self.transformer.transform(lon, lat)
        logger.info(
            f"Address: {address} -> {feature['properties']['label']}  - > Lambert93: ({lambert93_x:.2f}, {lambert93_y:.2f})")
        return lambert93_x, lambert93_y


coverage_service = CoverageService()
