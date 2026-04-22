"""
Data management service for historical disaster data and analytics
"""
from typing import List, Optional, Dict
from datetime import datetime, timedelta
import uuid
from collections import defaultdict
import random

from backend.app.models.data_management import (
    HistoricalDisasterData,
    DisasterDataCreate,
    DisasterDataUpdate,
    DisasterType,
    SeverityLevel,
    DisasterStatistics,
    PredictionAnalytics
)


class DataManagementService:
    """Service for managing disaster data and analytics"""
    
    def __init__(self):
        # In-memory storage (replace with database in production)
        self.data_store: Dict[str, HistoricalDisasterData] = {}
        self._initialize_sample_data()
    
    def _initialize_sample_data(self):
        """Initialize with sample historical data"""
        sample_data = [
            {
                "disaster_type": DisasterType.FLOOD,
                "date": datetime(2023, 7, 15, 10, 30),
                "location": "Mumbai, India",
                "latitude": 19.0760,
                "longitude": 72.8777,
                "severity": SeverityLevel.HIGH,
                "casualties": 45,
                "injuries": 230,
                "affected_population": 150000,
                "economic_loss": 5000000,
                "description": "Heavy monsoon flooding in Mumbai",
                "source": "National Disaster Management Authority"
            },
            {
                "disaster_type": DisasterType.EARTHQUAKE,
                "date": datetime(2023, 9, 8, 22, 11),
                "location": "Nepal",
                "latitude": 28.3949,
                "longitude": 84.1240,
                "severity": SeverityLevel.CRITICAL,
                "casualties": 289,
                "injuries": 1450,
                "affected_population": 500000,
                "economic_loss": 20000000,
                "description": "7.2 magnitude earthquake",
                "source": "USGS"
            },
            {
                "disaster_type": DisasterType.HURRICANE,
                "date": datetime(2023, 8, 23, 14, 0),
                "location": "Florida, USA",
                "latitude": 27.9944,
                "longitude": -81.7603,
                "severity": SeverityLevel.HIGH,
                "casualties": 12,
                "injuries": 89,
                "affected_population": 200000,
                "economic_loss": 15000000,
                "description": "Category 4 hurricane",
                "source": "NOAA"
            },
            {
                "disaster_type": DisasterType.FIRE,
                "date": datetime(2023, 6, 10, 16, 45),
                "location": "California, USA",
                "latitude": 36.7783,
                "longitude": -119.4179,
                "severity": SeverityLevel.MODERATE,
                "casualties": 8,
                "injuries": 45,
                "affected_population": 50000,
                "economic_loss": 8000000,
                "description": "Wildfire in forested area",
                "source": "Cal Fire"
            },
            {
                "disaster_type": DisasterType.FLOOD,
                "date": datetime(2022, 8, 20, 8, 0),
                "location": "Pakistan",
                "latitude": 30.3753,
                "longitude": 69.3451,
                "severity": SeverityLevel.CRITICAL,
                "casualties": 1500,
                "injuries": 5000,
                "affected_population": 33000000,
                "economic_loss": 30000000,
                "description": "Catastrophic monsoon floods",
                "source": "UN OCHA"
            }
        ]
        
        for data in sample_data:
            self.create_disaster_data(DisasterDataCreate(**data))
    
    def create_disaster_data(self, data: DisasterDataCreate) -> HistoricalDisasterData:
        """Create new disaster data entry"""
        disaster_id = str(uuid.uuid4())
        now = datetime.utcnow()
        
        disaster = HistoricalDisasterData(
            id=disaster_id,
            **data.dict(),
            created_at=now,
            updated_at=now
        )
        
        self.data_store[disaster_id] = disaster
        return disaster
    
    def get_disaster_data(self, disaster_id: str) -> Optional[HistoricalDisasterData]:
        """Get disaster data by ID"""
        return self.data_store.get(disaster_id)
    
    def get_all_disaster_data(
        self,
        disaster_type: Optional[DisasterType] = None,
        severity: Optional[SeverityLevel] = None,
        start_date: Optional[datetime] = None,
        end_date: Optional[datetime] = None,
        limit: int = 100,
        offset: int = 0
    ) -> List[HistoricalDisasterData]:
        """Get all disaster data with filters"""
        results = list(self.data_store.values())
        
        # Apply filters
        if disaster_type:
            results = [d for d in results if d.disaster_type == disaster_type]
        
        if severity:
            results = [d for d in results if d.severity == severity]
        
        if start_date:
            results = [d for d in results if d.date >= start_date]
        
        if end_date:
            results = [d for d in results if d.date <= end_date]
        
        # Sort by date descending
        results.sort(key=lambda x: x.date, reverse=True)
        
        # Apply pagination
        return results[offset:offset + limit]
    
    def update_disaster_data(
        self,
        disaster_id: str,
        update_data: DisasterDataUpdate
    ) -> Optional[HistoricalDisasterData]:
        """Update disaster data"""
        disaster = self.data_store.get(disaster_id)
        if not disaster:
            return None
        
        update_dict = update_data.dict(exclude_unset=True)
        for key, value in update_dict.items():
            setattr(disaster, key, value)
        
        disaster.updated_at = datetime.utcnow()
        return disaster
    
    def delete_disaster_data(self, disaster_id: str) -> bool:
        """Delete disaster data"""
        if disaster_id in self.data_store:
            del self.data_store[disaster_id]
            return True
        return False
    
    def get_statistics(
        self,
        start_date: Optional[datetime] = None,
        end_date: Optional[datetime] = None
    ) -> DisasterStatistics:
        """Get disaster statistics"""
        disasters = self.get_all_disaster_data(start_date=start_date, end_date=end_date, limit=1000)
        
        by_type = defaultdict(int)
        by_severity = defaultdict(int)
        total_casualties = 0
        total_injuries = 0
        total_affected = 0
        total_economic_loss = 0.0
        
        dates = []
        
        for disaster in disasters:
            by_type[disaster.disaster_type.value] += 1
            by_severity[disaster.severity.value] += 1
            total_casualties += disaster.casualties or 0
            total_injuries += disaster.injuries or 0
            total_affected += disaster.affected_population or 0
            total_economic_loss += disaster.economic_loss or 0
            dates.append(disaster.date)
        
        time_range = {}
        if dates:
            time_range = {
                "start": min(dates),
                "end": max(dates)
            }
        
        return DisasterStatistics(
            total_disasters=len(disasters),
            by_type=dict(by_type),
            by_severity=dict(by_severity),
            total_casualties=total_casualties,
            total_injuries=total_injuries,
            total_affected=total_affected,
            total_economic_loss=total_economic_loss,
            time_range=time_range
        )
    
    def get_prediction_analytics(
        self,
        latitude: float,
        longitude: float,
        disaster_type: Optional[DisasterType] = None
    ) -> List[PredictionAnalytics]:
        """Get prediction analytics for a location"""
        # Get historical data near the location (within ~100km radius)
        nearby_disasters = []
        for disaster in self.data_store.values():
            # Simple distance calculation (not accurate, just for demo)
            lat_diff = abs(disaster.latitude - latitude)
            lon_diff = abs(disaster.longitude - longitude)
            distance = ((lat_diff ** 2 + lon_diff ** 2) ** 0.5) * 111  # rough km conversion
            
            if distance <= 100:
                nearby_disasters.append(disaster)
        
        # Analyze by disaster type
        analytics = []
        disaster_types = [disaster_type] if disaster_type else list(DisasterType)
        
        for dtype in disaster_types:
            type_disasters = [d for d in nearby_disasters if d.disaster_type == dtype]
            
            if not type_disasters:
                continue
            
            # Calculate statistics
            frequency = len(type_disasters)
            last_occurrence = max(d.date for d in type_disasters) if type_disasters else None
            
            # Calculate risk score based on frequency and recency
            risk_score = min(frequency * 10 + (50 if last_occurrence and 
                            (datetime.utcnow() - last_occurrence).days < 365 else 0), 100)
            
            # Determine trend
            recent_count = len([d for d in type_disasters if 
                              (datetime.utcnow() - d.date).days <= 365])
            old_count = len([d for d in type_disasters if 
                           365 < (datetime.utcnow() - d.date).days <= 730])
            
            if recent_count > old_count:
                trend = "increasing"
            elif recent_count < old_count:
                trend = "decreasing"
            else:
                trend = "stable"
            
            # Predicted severity (based on historical average)
            avg_severity_map = {
                SeverityLevel.LOW: 1,
                SeverityLevel.MODERATE: 2,
                SeverityLevel.HIGH: 3,
                SeverityLevel.CRITICAL: 4
            }
            
            avg_severity_value = sum(avg_severity_map[d.severity] for d in type_disasters) / len(type_disasters)
            
            if avg_severity_value <= 1.5:
                predicted_severity = SeverityLevel.LOW
            elif avg_severity_value <= 2.5:
                predicted_severity = SeverityLevel.MODERATE
            elif avg_severity_value <= 3.5:
                predicted_severity = SeverityLevel.HIGH
            else:
                predicted_severity = SeverityLevel.CRITICAL
            
            # Confidence based on data points
            confidence = min(len(type_disasters) / 10, 1.0)
            
            analytics.append(PredictionAnalytics(
                disaster_type=dtype,
                risk_score=risk_score,
                predicted_severity=predicted_severity,
                confidence=confidence,
                historical_frequency=frequency,
                last_occurrence=last_occurrence,
                factors=[
                    f"Historical occurrences: {frequency}",
                    f"Trend: {trend}",
                    f"Last event: {last_occurrence.strftime('%Y-%m-%d') if last_occurrence else 'N/A'}"
                ],
                recommendations=[
                    "Maintain emergency preparedness kit",
                    "Review evacuation routes",
                    "Stay informed about weather conditions",
                    "Ensure emergency contact information is up to date"
                ],
                trend=trend
            ))
        
        # Sort by risk score
        analytics.sort(key=lambda x: x.risk_score, reverse=True)
        return analytics


# Global instance
data_management_service = DataManagementService()
