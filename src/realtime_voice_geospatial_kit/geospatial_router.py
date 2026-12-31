"""Haversine great-circle distance and deterministic nearest-branch geospatial router."""

from __future__ import annotations

import math
from typing import Iterable

from .schemas import BranchLocation, GeoCoordinate, NearestBranchResult

EARTH_RADIUS_KM = 6371.0088
KM_TO_MILES = 0.621371192


def haversine_km(origin: GeoCoordinate, destination: GeoCoordinate) -> float:
    lat1 = math.radians(origin.latitude)
    lon1 = math.radians(origin.longitude)
    lat2 = math.radians(destination.latitude)
    lon2 = math.radians(destination.longitude)

    dlat = lat2 - lat1
    dlon = lon2 - lon1

    a = math.sin(dlat / 2.0) ** 2 + math.cos(lat1) * math.cos(lat2) * (math.sin(dlon / 2.0) ** 2)
    c = 2.0 * math.atan2(math.sqrt(a), math.sqrt(max(0.0, 1.0 - a)))
    return EARTH_RADIUS_KM * c


class GeospatialBranchRouter:
    def __init__(self, branches: Iterable[BranchLocation], avg_city_speed_kmh: float = 48.0) -> None:
        self._branches = list(branches)
        self._avg_speed_kmh = max(5.0, avg_city_speed_kmh)

    def find_nearest(
        self,
        origin: GeoCoordinate,
        *,
        only_open: bool = True,
        required_capabilities: Iterable[str] = (),
        top_k: int = 3,
    ) -> list[NearestBranchResult]:
        req_caps = set(required_capabilities)
        candidates: list[NearestBranchResult] = []

        for branch in self._branches:
            if only_open and not branch.is_open:
                continue
            if req_caps and not req_caps.issubset(set(branch.capabilities)):
                continue

            dist_km = haversine_km(origin, branch.coordinate)
            dist_miles = dist_km * KM_TO_MILES
            drive_min = (dist_km / self._avg_speed_kmh) * 60.0

            candidates.append(
                NearestBranchResult(
                    branch=branch,
                    distance_km=round(dist_km, 3),
                    distance_miles=round(dist_miles, 3),
                    estimated_drive_minutes=round(drive_min, 1),
                )
            )

        candidates.sort(key=lambda r: (r.distance_km, r.branch.branch_id))
        return candidates[: max(1, top_k)]
