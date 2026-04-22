"""
Data management API endpoints for historical disaster data
"""
from fastapi import APIRouter, Depends, HTTPException, status, Query
from typing import List, Optional
from datetime import datetime

from backend.app.models.data_management import (
    HistoricalDisasterData,
    DisasterDataCreate,
    DisasterDataUpdate,
    DisasterType,
    SeverityLevel,
    DisasterStatistics,
    PredictionAnalytics
)
from backend.app.services.data_management_service import data_management_service
from backend.app.api.auth import get_current_admin

router = APIRouter()


@router.get("/data/disasters", response_model=List[HistoricalDisasterData])
async def get_all_disasters(
    disaster_type: Optional[DisasterType] = None,
    severity: Optional[SeverityLevel] = None,
    start_date: Optional[datetime] = None,
    end_date: Optional[datetime] = None,
    limit: int = Query(100, ge=1, le=1000),
    offset: int = Query(0, ge=0)
):
    """
    Get all historical disaster data with optional filters
    Public endpoint - no authentication required
    """
    return data_management_service.get_all_disaster_data(
        disaster_type=disaster_type,
        severity=severity,
        start_date=start_date,
        end_date=end_date,
        limit=limit,
        offset=offset
    )


@router.get("/data/disasters/{disaster_id}", response_model=HistoricalDisasterData)
async def get_disaster(disaster_id: str):
    """
    Get specific disaster data by ID
    Public endpoint - no authentication required
    """
    disaster = data_management_service.get_disaster_data(disaster_id)
    if not disaster:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="Disaster data not found"
        )
    return disaster


@router.get("/data/statistics", response_model=DisasterStatistics)
async def get_statistics(
    start_date: Optional[datetime] = None,
    end_date: Optional[datetime] = None
):
    """
    Get disaster statistics
    Public endpoint - no authentication required
    """
    return data_management_service.get_statistics(
        start_date=start_date,
        end_date=end_date
    )


@router.get("/data/analytics", response_model=List[PredictionAnalytics])
async def get_prediction_analytics(
    latitude: float = Query(..., ge=-90, le=90),
    longitude: float = Query(..., ge=-180, le=180),
    disaster_type: Optional[DisasterType] = None
):
    """
    Get prediction analytics based on historical data for a location
    Public endpoint - no authentication required
    """
    return data_management_service.get_prediction_analytics(
        latitude=latitude,
        longitude=longitude,
        disaster_type=disaster_type
    )


# Admin-only endpoints (require authentication)

@router.post("/data/disasters", response_model=HistoricalDisasterData)
async def create_disaster(
    data: DisasterDataCreate,
    current_admin: dict = Depends(get_current_admin)
):
    """
    Create new disaster data entry (Admin only)
    """
    return data_management_service.create_disaster_data(data)


@router.put("/data/disasters/{disaster_id}", response_model=HistoricalDisasterData)
async def update_disaster(
    disaster_id: str,
    update_data: DisasterDataUpdate,
    current_admin: dict = Depends(get_current_admin)
):
    """
    Update disaster data (Admin only)
    """
    disaster = data_management_service.update_disaster_data(disaster_id, update_data)
    if not disaster:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="Disaster data not found"
        )
    return disaster


@router.delete("/data/disasters/{disaster_id}")
async def delete_disaster(
    disaster_id: str,
    current_admin: dict = Depends(get_current_admin)
):
    """
    Delete disaster data (Admin only)
    """
    success = data_management_service.delete_disaster_data(disaster_id)
    if not success:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="Disaster data not found"
        )
    return {"message": "Disaster data deleted successfully", "id": disaster_id}
