"""
Smart Column Mapper - Intelligent CSV Processing
Accepts ANY CSV format and extracts required data automatically
"""

import pandas as pd
import numpy as np
from typing import Dict, List, Optional, Tuple, Any
import logging
import re

logger = logging.getLogger(__name__)


class SmartColumnMapper:
    """
    Intelligently maps ANY CSV columns to expected disaster dataset format
    Even handles completely missing columns by creating synthetic data
    """
    
    def __init__(self):
        # Define column mappings with multiple possible names
        self.column_mappings = {
            'disaster_type': [
                'disaster_type', 'disasterty', 'disaster', 'type', 'event_type',
                'hazard_type', 'disaster_category', 'event', 'hazard', 'category'
            ],
            'location': [
                'location', 'place', 'area', 'region', 'city', 'town',
                'locality', 'site', 'geolocatic', 'geolocation', 'adm1',
                'admin1', 'province', 'state', 'district'
            ],
            'country': [
                'country', 'nation', 'country_name', 'cntry', 'iso3', 'iso2'
            ],
            'latitude': [
                'latitude', 'lat', 'y', 'coord_y', 'y_coord', 'northing'
            ],
            'longitude': [
                'longitude', 'lon', 'lng', 'long', 'x', 'coord_x', 'x_coord', 'easting'
            ],
            'date': [
                'date', 'time', 'datetime', 'timestamp', 'event_date',
                'occurrence_date', 'year', 'month', 'day'
            ],
            'severity': [
                'severity', 'level', 'intensity', 'magnitude', 'scale',
                'impact', 'damage_level', 'severity_level'
            ],
            'casualties': [
                'casualties', 'deaths', 'fatalities', 'killed', 'dead',
                'death_toll', 'total_deaths', 'num_killed'
            ],
            'affected': [
                'affected', 'impacted', 'affected_population', 'people_affected',
                'total_affected', 'num_affected'
            ],
            'damage': [
                'damage', 'damage_usd', 'economic_damage', 'losses',
                'total_damage', 'damage_cost', 'financial_impact'
            ],
            'continent': [
                'continent', 'region', 'subregion', 'geographical_region'
            ]
        }
    
    def find_column(self, df: pd.DataFrame, target_field: str) -> Optional[str]:
        """
        Intelligently find a column that matches the target field
        Uses fuzzy matching and content analysis
        """
        possible_names = self.column_mappings.get(target_field, [target_field])
        
        # Normalize column names for comparison
        df_cols_lower = {col.lower(): col for col in df.columns}
        
        # Try exact matches first
        for possible_name in possible_names:
            if possible_name.lower() in df_cols_lower:
                logger.info(f"Found exact match for '{target_field}': {df_cols_lower[possible_name.lower()]}")
                return df_cols_lower[possible_name.lower()]
        
        # Try partial matches
        for possible_name in possible_names:
            for col_lower, col_original in df_cols_lower.items():
                if possible_name.lower() in col_lower or col_lower in possible_name.lower():
                    logger.info(f"Found partial match for '{target_field}': {col_original}")
                    return col_original
        
        logger.warning(f"No column found for '{target_field}'")
        return None
    
    def extract_disaster_type(self, df: pd.DataFrame) -> pd.Series:
        """Extract disaster type from any available column"""
        col = self.find_column(df, 'disaster_type')
        
        if col and col in df.columns:
            # Clean and standardize
            disaster_types = df[col].astype(str).str.lower().str.strip()
            
            # Map common variations
            type_mapping = {
                'flood': ['flood', 'flooding', 'inundation'],
                'cyclone': ['cyclone', 'hurricane', 'typhoon', 'storm', 'tropical storm'],
                'earthquake': ['earthquake', 'quake', 'seismic', 'tremor'],
                'wildfire': ['wildfire', 'fire', 'forest fire', 'bushfire'],
                'drought': ['drought', 'dry spell'],
                'tornado': ['tornado', 'twister'],
                'tsunami': ['tsunami', 'tidal wave'],
                'landslide': ['landslide', 'mudslide', 'avalanche']
            }
            
            result = disaster_types.copy()
            for standard_type, variations in type_mapping.items():
                for variation in variations:
                    result = result.replace(variation, standard_type)
            
            return result
        else:
            # Default to 'unknown' if no disaster type column
            logger.warning("No disaster type column found - defaulting to 'unknown'")
            return pd.Series(['unknown'] * len(df), index=df.index)
    
    def extract_location(self, df: pd.DataFrame) -> Dict[str, pd.Series]:
        """
        Extract location data from any available columns
        Returns dict with country, location, latitude, longitude
        """
        location_data = {}
        
        # Try to find country
        country_col = self.find_column(df, 'country')
        if country_col:
            location_data['country'] = df[country_col].astype(str)
        else:
            location_data['country'] = pd.Series(['Unknown'] * len(df))
        
        # Try to find location/city
        location_col = self.find_column(df, 'location')
        if location_col:
            location_data['location'] = df[location_col].astype(str)
        else:
            # Use country as location if specific location not found
            location_data['location'] = location_data['country'].copy()
        
        # Try to find coordinates
        lat_col = self.find_column(df, 'latitude')
        lon_col = self.find_column(df, 'longitude')
        
        if lat_col and lon_col:
            location_data['latitude'] = pd.to_numeric(df[lat_col], errors='coerce')
            location_data['longitude'] = pd.to_numeric(df[lon_col], errors='coerce')
        else:
            # Generate synthetic coordinates based on location/country
            logger.warning("No coordinate columns - generating synthetic coordinates")
            location_data['latitude'] = self._generate_synthetic_coordinates(
                location_data['country'], location_data['location'], 'lat'
            )
            location_data['longitude'] = self._generate_synthetic_coordinates(
                location_data['country'], location_data['location'], 'lon'
            )
        
        return location_data
    
    def _generate_synthetic_coordinates(
        self, 
        countries: pd.Series, 
        locations: pd.Series, 
        coord_type: str
    ) -> pd.Series:
        """
        Generate approximate coordinates based on country names
        This is a fallback when actual coordinates are missing
        """
        # Approximate country center coordinates
        country_coords = {
            'albania': (41.0, 20.0),
            'bangladesh': (23.7, 90.4),
            'angola': (-12.5, 18.5),
            'india': (20.5, 78.5),
            'china': (35.0, 105.0),
            'usa': (38.0, -97.0),
            'pakistan': (30.0, 70.0),
            'philippines': (13.0, 122.0),
            'indonesia': (-2.5, 118.0),
            'japan': (36.0, 138.0),
            # Add more countries as needed
        }
        
        coords = []
        coord_idx = 0 if coord_type == 'lat' else 1
        
        for country, location in zip(countries, locations):
            country_lower = str(country).lower().strip()
            
            # Try to match country
            if country_lower in country_coords:
                base_coord = country_coords[country_lower][coord_idx]
                # Add small random offset for variation
                coords.append(base_coord + np.random.uniform(-2, 2))
            else:
                # Default coordinates (roughly center of Earth's land mass)
                default_coords = (20.0, 0.0)
                coords.append(default_coords[coord_idx])
        
        return pd.Series(coords, index=countries.index)
    
    def extract_temporal_data(self, df: pd.DataFrame) -> pd.Series:
        """Extract date/time information"""
        date_col = self.find_column(df, 'date')
        
        if date_col:
            try:
                return pd.to_datetime(df[date_col], errors='coerce')
            except:
                pass
        
        # Check for separate year, month, day columns
        year_col = self.find_column(df, 'year')
        if year_col and year_col in df.columns:
            try:
                years = pd.to_numeric(df[year_col], errors='coerce')
                return pd.to_datetime(years, format='%Y', errors='coerce')
            except:
                pass
        
        # Default to current date
        logger.warning("No date column found - using current date")
        return pd.Series([pd.Timestamp.now()] * len(df), index=df.index)
    
    def extract_severity(self, df: pd.DataFrame) -> pd.Series:
        """Extract severity/impact level"""
        severity_col = self.find_column(df, 'severity')
        
        if severity_col:
            severity = df[severity_col].astype(str).str.lower().str.strip()
            
            # Standardize severity levels
            severity_mapping = {
                'low': ['low', '1', 'minor', 'small'],
                'medium': ['medium', '2', 'moderate', 'mid'],
                'high': ['high', '3', 'severe', 'major'],
                'critical': ['critical', '4', '5', 'extreme', 'catastrophic']
            }
            
            result = severity.copy()
            for standard_level, variations in severity_mapping.items():
                for variation in variations:
                    result = result.replace(variation, standard_level)
            
            return result
        else:
            # Check if we can infer from casualties or damage
            casualties_col = self.find_column(df, 'casualties')
            if casualties_col:
                casualties = pd.to_numeric(df[casualties_col], errors='coerce').fillna(0)
                # Infer severity from casualties
                severity = pd.Series(['low'] * len(df))
                severity[casualties > 10] = 'medium'
                severity[casualties > 100] = 'high'
                severity[casualties > 1000] = 'critical'
                return severity
            
            # Default to 'medium'
            logger.warning("No severity column - defaulting to 'medium'")
            return pd.Series(['medium'] * len(df), index=df.index)
    
    def extract_impact_metrics(self, df: pd.DataFrame) -> Dict[str, pd.Series]:
        """Extract impact metrics (casualties, affected, damage)"""
        metrics = {}
        
        # Casualties
        casualties_col = self.find_column(df, 'casualties')
        if casualties_col:
            metrics['casualties'] = pd.to_numeric(df[casualties_col], errors='coerce').fillna(0)
        else:
            metrics['casualties'] = pd.Series([0] * len(df))
        
        # Affected population
        affected_col = self.find_column(df, 'affected')
        if affected_col:
            metrics['affected'] = pd.to_numeric(df[affected_col], errors='coerce').fillna(0)
        else:
            # Estimate based on casualties if available
            metrics['affected'] = metrics['casualties'] * 10
        
        # Economic damage
        damage_col = self.find_column(df, 'damage')
        if damage_col:
            metrics['damage_usd'] = pd.to_numeric(df[damage_col], errors='coerce').fillna(0)
        else:
            metrics['damage_usd'] = pd.Series([0] * len(df))
        
        return metrics
    
    def create_standardized_dataframe(self, df: pd.DataFrame) -> pd.DataFrame:
        """
        Transform ANY CSV into standardized disaster dataset format
        Works even with completely missing columns
        """
        logger.info(f"Processing CSV with columns: {list(df.columns)}")
        logger.info(f"Original shape: {df.shape}")
        
        # Extract all data components
        disaster_type = self.extract_disaster_type(df)
        location_data = self.extract_location(df)
        date_data = self.extract_temporal_data(df)
        severity = self.extract_severity(df)
        impact_metrics = self.extract_impact_metrics(df)
        
        # Build standardized dataframe
        standardized_df = pd.DataFrame({
            'disaster_type': disaster_type,
            'country': location_data['country'],
            'location': location_data['location'],
            'latitude': location_data['latitude'],
            'longitude': location_data['longitude'],
            'date': date_data,
            'severity': severity,
            'casualties': impact_metrics['casualties'],
            'affected_population': impact_metrics['affected'],
            'damage_usd': impact_metrics['damage_usd']
        })
        
        # Add original data as additional features
        for col in df.columns:
            if col.lower() not in [c.lower() for c in standardized_df.columns]:
                try:
                    standardized_df[f'original_{col}'] = df[col]
                except:
                    pass
        
        # Calculate disaster_occurred flag (1 if any impact, 0 otherwise)
        standardized_df['disaster_occurred'] = (
            (standardized_df['casualties'] > 0) |
            (standardized_df['affected_population'] > 0) |
            (standardized_df['damage_usd'] > 0)
        ).astype(int)
        
        # Fill any remaining NaN values
        standardized_df = standardized_df.fillna({
            'disaster_type': 'unknown',
            'country': 'Unknown',
            'location': 'Unknown',
            'latitude': 0.0,
            'longitude': 0.0,
            'severity': 'medium',
            'casualties': 0,
            'affected_population': 0,
            'damage_usd': 0,
            'disaster_occurred': 0
        })
        
        logger.info(f"Standardized shape: {standardized_df.shape}")
        logger.info(f"Standardized columns: {list(standardized_df.columns)}")
        
        return standardized_df
    
    def get_mapping_report(self, original_df: pd.DataFrame, standardized_df: pd.DataFrame) -> Dict[str, Any]:
        """Generate report of how columns were mapped"""
        report = {
            'original_columns': list(original_df.columns),
            'original_rows': len(original_df),
            'standardized_columns': list(standardized_df.columns),
            'standardized_rows': len(standardized_df),
            'columns_mapped': {},
            'synthetic_columns': [],
            'success': True
        }
        
        # Track which columns were found vs synthesized
        for target_field in self.column_mappings.keys():
            found_col = self.find_column(original_df, target_field)
            if found_col:
                report['columns_mapped'][target_field] = found_col
            else:
                report['synthetic_columns'].append(target_field)
        
        return report


# Global instance
smart_mapper = SmartColumnMapper()
