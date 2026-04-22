"""
Database Service for AI Training Data Management
Stores disaster datasets separately by type using SQLite
"""

import sqlite3
import json
import logging
from pathlib import Path
from typing import List, Dict, Any, Optional
from datetime import datetime
import pandas as pd

logger = logging.getLogger(__name__)


class DisasterDatabaseService:
    """
    Manages disaster datasets in SQLite database.
    Separates data by disaster type for AI training.

    Default DB path: backend/disaster_prediction.db
    (run_backend.py sets PROJECT_ROOT as cwd, so relative paths resolve correctly)
    """

    def __init__(self, db_path: str = "backend/disaster_prediction.db"):
        self.db_path = Path(db_path)
        self.db_path.parent.mkdir(parents=True, exist_ok=True)
        self.conn = None
        self._init_database()
    
    def _get_connection(self):
        """Get database connection"""
        if self.conn is None:
            self.conn = sqlite3.connect(str(self.db_path), check_same_thread=False)
            self.conn.row_factory = sqlite3.Row
        return self.conn
    
    def _init_database(self):
        """Initialize database schema with separate tables for each disaster type"""
        conn = self._get_connection()
        cursor = conn.cursor()
        
        # Main datasets registry table
        cursor.execute("""
            CREATE TABLE IF NOT EXISTS datasets (
                dataset_id TEXT PRIMARY KEY,
                disaster_type TEXT NOT NULL,
                filename TEXT NOT NULL,
                uploaded_by TEXT,
                upload_date TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
                total_rows INTEGER,
                total_columns INTEGER,
                data_quality_score INTEGER,
                preprocessing_applied TEXT,
                description TEXT,
                status TEXT DEFAULT 'active'
            )
        """)
        
        # Flood disaster data
        cursor.execute("""
            CREATE TABLE IF NOT EXISTS flood_data (
                id INTEGER PRIMARY KEY AUTOINCREMENT,
                dataset_id TEXT,
                rainfall REAL,
                water_level REAL,
                river_discharge REAL,
                soil_moisture REAL,
                temperature REAL,
                humidity REAL,
                location TEXT,
                latitude REAL,
                longitude REAL,
                date_recorded TIMESTAMP,
                flood_occurred INTEGER,
                severity_level TEXT,
                FOREIGN KEY (dataset_id) REFERENCES datasets(dataset_id)
            )
        """)
        
        # Cyclone disaster data
        cursor.execute("""
            CREATE TABLE IF NOT EXISTS cyclone_data (
                id INTEGER PRIMARY KEY AUTOINCREMENT,
                dataset_id TEXT,
                wind_speed REAL,
                pressure REAL,
                temperature REAL,
                humidity REAL,
                sea_surface_temp REAL,
                location TEXT,
                latitude REAL,
                longitude REAL,
                date_recorded TIMESTAMP,
                cyclone_occurred INTEGER,
                category TEXT,
                FOREIGN KEY (dataset_id) REFERENCES datasets(dataset_id)
            )
        """)
        
        # Earthquake disaster data
        cursor.execute("""
            CREATE TABLE IF NOT EXISTS earthquake_data (
                id INTEGER PRIMARY KEY AUTOINCREMENT,
                dataset_id TEXT,
                magnitude REAL,
                depth REAL,
                latitude REAL,
                longitude REAL,
                location TEXT,
                date_recorded TIMESTAMP,
                earthquake_occurred INTEGER,
                damage_level TEXT,
                FOREIGN KEY (dataset_id) REFERENCES datasets(dataset_id)
            )
        """)
        
        # Wildfire disaster data
        cursor.execute("""
            CREATE TABLE IF NOT EXISTS wildfire_data (
                id INTEGER PRIMARY KEY AUTOINCREMENT,
                dataset_id TEXT,
                temperature REAL,
                humidity REAL,
                wind_speed REAL,
                vegetation_index REAL,
                rainfall REAL,
                location TEXT,
                latitude REAL,
                longitude REAL,
                date_recorded TIMESTAMP,
                fire_occurred INTEGER,
                burn_area REAL,
                FOREIGN KEY (dataset_id) REFERENCES datasets(dataset_id)
            )
        """)
        
        # All disasters combined (for general model)
        cursor.execute("""
            CREATE TABLE IF NOT EXISTS all_disasters_data (
                id INTEGER PRIMARY KEY AUTOINCREMENT,
                dataset_id TEXT,
                disaster_type TEXT,
                feature_data TEXT,
                location TEXT,
                latitude REAL,
                longitude REAL,
                date_recorded TIMESTAMP,
                disaster_occurred INTEGER,
                severity TEXT,
                FOREIGN KEY (dataset_id) REFERENCES datasets(dataset_id)
            )
        """)
        
        # Training models registry
        cursor.execute("""
            CREATE TABLE IF NOT EXISTS trained_models (
                model_id TEXT PRIMARY KEY,
                model_name TEXT NOT NULL,
                disaster_type TEXT NOT NULL,
                dataset_id TEXT,
                accuracy REAL,
                precision_score REAL,
                recall REAL,
                f1_score REAL,
                training_date TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
                model_path TEXT,
                status TEXT DEFAULT 'deployed',
                version INTEGER DEFAULT 1,
                FOREIGN KEY (dataset_id) REFERENCES datasets(dataset_id)
            )
        """)
        
        # Training jobs tracking
        cursor.execute("""
            CREATE TABLE IF NOT EXISTS training_jobs (
                job_id TEXT PRIMARY KEY,
                dataset_id TEXT,
                disaster_type TEXT,
                model_name TEXT,
                status TEXT DEFAULT 'pending',
                progress INTEGER DEFAULT 0,
                started_at TIMESTAMP,
                completed_at TIMESTAMP,
                error_message TEXT,
                FOREIGN KEY (dataset_id) REFERENCES datasets(dataset_id)
            )
        """)
        
        # Create indexes for better query performance
        cursor.execute("CREATE INDEX IF NOT EXISTS idx_datasets_type ON datasets(disaster_type)")
        cursor.execute("CREATE INDEX IF NOT EXISTS idx_flood_dataset ON flood_data(dataset_id)")
        cursor.execute("CREATE INDEX IF NOT EXISTS idx_cyclone_dataset ON cyclone_data(dataset_id)")
        cursor.execute("CREATE INDEX IF NOT EXISTS idx_earthquake_dataset ON earthquake_data(dataset_id)")
        cursor.execute("CREATE INDEX IF NOT EXISTS idx_wildfire_dataset ON wildfire_data(dataset_id)")
        cursor.execute("CREATE INDEX IF NOT EXISTS idx_all_disasters_dataset ON all_disasters_data(dataset_id)")
        cursor.execute("CREATE INDEX IF NOT EXISTS idx_models_type ON trained_models(disaster_type)")
        
        conn.commit()
        logger.info("Database initialized successfully with disaster-specific tables")
    
    def register_dataset(self, dataset_info: Dict[str, Any]) -> str:
        """Register a new dataset in the database"""
        conn = self._get_connection()
        cursor = conn.cursor()
        
        cursor.execute("""
            INSERT INTO datasets (
                dataset_id, disaster_type, filename, uploaded_by,
                total_rows, total_columns, data_quality_score,
                preprocessing_applied, description
            ) VALUES (?, ?, ?, ?, ?, ?, ?, ?, ?)
        """, (
            dataset_info['dataset_id'],
            dataset_info['disaster_type'],
            dataset_info['filename'],
            dataset_info.get('uploaded_by', 'admin'),
            dataset_info.get('total_rows', 0),
            dataset_info.get('total_columns', 0),
            dataset_info.get('data_quality_score', 0),
            json.dumps(dataset_info.get('preprocessing_applied', {})),
            dataset_info.get('description', '')
        ))
        
        conn.commit()
        logger.info(f"Dataset {dataset_info['dataset_id']} registered successfully")
        return dataset_info['dataset_id']
    
    def store_disaster_data(self, df: pd.DataFrame, dataset_id: str, disaster_type: str):
        """Store disaster data in appropriate table based on type"""
        conn = self._get_connection()
        
        if disaster_type == 'all':
            # Store in all_disasters_data table
            self._store_all_disasters(df, dataset_id, conn)
        elif disaster_type == 'flood':
            self._store_flood_data(df, dataset_id, conn)
        elif disaster_type == 'cyclone':
            self._store_cyclone_data(df, dataset_id, conn)
        elif disaster_type == 'earthquake':
            self._store_earthquake_data(df, dataset_id, conn)
        elif disaster_type == 'wildfire':
            self._store_wildfire_data(df, dataset_id, conn)
        else:
            logger.warning(f"Unknown disaster type: {disaster_type}")
        
        conn.commit()
        logger.info(f"Stored {len(df)} rows of {disaster_type} data")
    
    def _store_flood_data(self, df: pd.DataFrame, dataset_id: str, conn):
        """Store flood-specific data"""
        for _, row in df.iterrows():
            conn.execute("""
                INSERT INTO flood_data (
                    dataset_id, rainfall, water_level, river_discharge,
                    soil_moisture, temperature, humidity, location,
                    latitude, longitude, date_recorded, flood_occurred, severity_level
                ) VALUES (?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?)
            """, (
                dataset_id,
                row.get('rainfall', 0),
                row.get('water_level', 0),
                row.get('river_discharge', 0),
                row.get('soil_moisture', 0),
                row.get('temperature', 0),
                row.get('humidity', 0),
                row.get('location', ''),
                row.get('latitude', 0),
                row.get('longitude', 0),
                row.get('date', datetime.now().isoformat()),
                row.get('flood_occurred', 0),
                row.get('severity', 'low')
            ))
    
    def _store_cyclone_data(self, df: pd.DataFrame, dataset_id: str, conn):
        """Store cyclone-specific data"""
        for _, row in df.iterrows():
            conn.execute("""
                INSERT INTO cyclone_data (
                    dataset_id, wind_speed, pressure, temperature, humidity,
                    sea_surface_temp, location, latitude, longitude,
                    date_recorded, cyclone_occurred, category
                ) VALUES (?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?)
            """, (
                dataset_id,
                row.get('wind_speed', 0),
                row.get('pressure', 0),
                row.get('temperature', 0),
                row.get('humidity', 0),
                row.get('sea_surface_temp', 0),
                row.get('location', ''),
                row.get('latitude', 0),
                row.get('longitude', 0),
                row.get('date', datetime.now().isoformat()),
                row.get('cyclone_occurred', 0),
                row.get('category', 'low')
            ))
    
    def _store_earthquake_data(self, df: pd.DataFrame, dataset_id: str, conn):
        """Store earthquake-specific data"""
        for _, row in df.iterrows():
            conn.execute("""
                INSERT INTO earthquake_data (
                    dataset_id, magnitude, depth, latitude, longitude,
                    location, date_recorded, earthquake_occurred, damage_level
                ) VALUES (?, ?, ?, ?, ?, ?, ?, ?, ?)
            """, (
                dataset_id,
                row.get('magnitude', 0),
                row.get('depth', 0),
                row.get('latitude', 0),
                row.get('longitude', 0),
                row.get('location', ''),
                row.get('date', datetime.now().isoformat()),
                row.get('earthquake_occurred', 0),
                row.get('damage_level', 'low')
            ))
    
    def _store_wildfire_data(self, df: pd.DataFrame, dataset_id: str, conn):
        """Store wildfire-specific data"""
        for _, row in df.iterrows():
            conn.execute("""
                INSERT INTO wildfire_data (
                    dataset_id, temperature, humidity, wind_speed,
                    vegetation_index, rainfall, location, latitude, longitude,
                    date_recorded, fire_occurred, burn_area
                ) VALUES (?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?)
            """, (
                dataset_id,
                row.get('temperature', 0),
                row.get('humidity', 0),
                row.get('wind_speed', 0),
                row.get('vegetation_index', 0),
                row.get('rainfall', 0),
                row.get('location', ''),
                row.get('latitude', 0),
                row.get('longitude', 0),
                row.get('date', datetime.now().isoformat()),
                row.get('fire_occurred', 0),
                row.get('burn_area', 0)
            ))
    
    def _store_all_disasters(self, df: pd.DataFrame, dataset_id: str, conn):
        """Store combined disaster data"""
        for _, row in df.iterrows():
            conn.execute("""
                INSERT INTO all_disasters_data (
                    dataset_id, disaster_type, feature_data, location,
                    latitude, longitude, date_recorded, disaster_occurred, severity
                ) VALUES (?, ?, ?, ?, ?, ?, ?, ?, ?)
            """, (
                dataset_id,
                row.get('disaster_type', 'unknown'),
                json.dumps(row.to_dict()),
                row.get('location', ''),
                row.get('latitude', 0),
                row.get('longitude', 0),
                row.get('date', datetime.now().isoformat()),
                row.get('disaster_occurred', 0),
                row.get('severity', 'low')
            ))
    
    def get_training_data(self, disaster_type: str, dataset_id: Optional[str] = None) -> pd.DataFrame:
        """Retrieve training data for specific disaster type"""
        conn = self._get_connection()
        
        if disaster_type == 'flood':
            query = "SELECT * FROM flood_data"
        elif disaster_type == 'cyclone':
            query = "SELECT * FROM cyclone_data"
        elif disaster_type == 'earthquake':
            query = "SELECT * FROM earthquake_data"
        elif disaster_type == 'wildfire':
            query = "SELECT * FROM wildfire_data"
        elif disaster_type == 'all':
            query = "SELECT * FROM all_disasters_data"
        else:
            return pd.DataFrame()
        
        if dataset_id:
            query += f" WHERE dataset_id = '{dataset_id}'"
        
        df = pd.read_sql_query(query, conn)
        logger.info(f"Retrieved {len(df)} rows for {disaster_type} training")
        return df
    
    def get_all_datasets(self) -> List[Dict]:
        """Get all registered datasets"""
        conn = self._get_connection()
        cursor = conn.cursor()
        
        cursor.execute("SELECT * FROM datasets ORDER BY upload_date DESC")
        rows = cursor.fetchall()
        
        datasets = []
        for row in rows:
            datasets.append({
                'dataset_id': row['dataset_id'],
                'disaster_type': row['disaster_type'],
                'filename': row['filename'],
                'uploaded_by': row['uploaded_by'],
                'upload_date': row['upload_date'],
                'total_rows': row['total_rows'],
                'total_columns': row['total_columns'],
                'data_quality_score': row['data_quality_score'],
                'status': row['status']
            })
        
        return datasets
    
    def get_datasets_by_type(self, disaster_type: str) -> List[Dict]:
        """Get datasets filtered by disaster type"""
        conn = self._get_connection()
        cursor = conn.cursor()
        
        cursor.execute(
            "SELECT * FROM datasets WHERE disaster_type = ? ORDER BY upload_date DESC",
            (disaster_type,)
        )
        rows = cursor.fetchall()
        
        return [dict(row) for row in rows]
    
    def get_dataset_stats(self, disaster_type: Optional[str] = None) -> Dict:
        """Get statistics about stored datasets"""
        conn = self._get_connection()
        cursor = conn.cursor()
        
        stats = {}
        
        if disaster_type:
            cursor.execute(
                "SELECT COUNT(*) as count, SUM(total_rows) as total_rows FROM datasets WHERE disaster_type = ?",
                (disaster_type,)
            )
        else:
            cursor.execute("SELECT COUNT(*) as count, SUM(total_rows) as total_rows FROM datasets")
        
        result = cursor.fetchone()
        stats['total_datasets'] = result['count']
        stats['total_rows'] = result['total_rows'] or 0
        
        # Get counts by disaster type
        cursor.execute("""
            SELECT disaster_type, COUNT(*) as count, SUM(total_rows) as rows
            FROM datasets
            GROUP BY disaster_type
        """)
        
        stats['by_type'] = {}
        for row in cursor.fetchall():
            stats['by_type'][row['disaster_type']] = {
                'datasets': row['count'],
                'total_rows': row['rows']
            }
        
        return stats
    
    def close(self):
        """Close database connection"""
        if self.conn:
            self.conn.close()
            self.conn = None
