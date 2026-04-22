"""
Modern Database Configuration and Connection Management
Features:
- Async SQLAlchemy with connection pooling
- Multiple database support (SQLite, PostgreSQL)
- Automatic migrations and health checks
- Connection retry logic and monitoring
"""

import os
import asyncio
import logging
from typing import AsyncGenerator, Optional, Dict, Any
from contextlib import asynccontextmanager

from sqlalchemy.ext.asyncio import (
    AsyncSession, 
    async_sessionmaker, 
    create_async_engine,
    AsyncEngine
)
from sqlalchemy.pool import StaticPool, QueuePool
from sqlalchemy.sql import text
from sqlalchemy import event
from sqlalchemy.engine import Engine
import sqlite3

from .models import Base

logger = logging.getLogger(__name__)

class DatabaseConfig:
    """Database configuration management"""
    
    def __init__(self):
        self.database_url = self._get_database_url()
        self.echo_sql = os.getenv("DB_ECHO", "false").lower() == "true"
        self.pool_size = int(os.getenv("DB_POOL_SIZE", "5"))
        self.max_overflow = int(os.getenv("DB_MAX_OVERFLOW", "10"))
        self.pool_timeout = int(os.getenv("DB_POOL_TIMEOUT", "30"))
        self.pool_recycle = int(os.getenv("DB_POOL_RECYCLE", "3600"))
    
    def _get_database_url(self) -> str:
        """Get database URL from environment"""
        # Check for explicit DATABASE_URL first (can be Postgres or SQLite)
        if postgres_url := os.getenv("DATABASE_URL"):
            # Normalize Postgres URL
            if postgres_url.startswith("postgres://"):
                postgres_url = postgres_url.replace("postgres://", "postgresql+asyncpg://", 1)
            # Ensure SQLite uses async driver if provided as sqlite://
            if postgres_url.startswith("sqlite://"):
                if "sqlite+aiosqlite" not in postgres_url:
                    postgres_url = (
                        postgres_url.replace("sqlite:///", "sqlite+aiosqlite:///")
                                     .replace("sqlite://", "sqlite+aiosqlite://", 1)
                    )
            return postgres_url
        
        # Check for explicit PostgreSQL config
        if all([
            os.getenv("DB_HOST"),
            os.getenv("DB_NAME"),
            os.getenv("DB_USER"),
            os.getenv("DB_PASSWORD")
        ]):
            host = os.getenv("DB_HOST")
            port = os.getenv("DB_PORT", "5432")
            name = os.getenv("DB_NAME")
            user = os.getenv("DB_USER")
            password = os.getenv("DB_PASSWORD")
            return f"postgresql+asyncpg://{user}:{password}@{host}:{port}/{name}"
        
        # Fallback to SQLite (development)
        # Default: backend/disaster_prediction.db  (PROJECT_ROOT is set by run_backend.py)
        db_path = os.getenv("SQLITE_DB_PATH", "backend/disaster_prediction.db")
        parent = os.path.dirname(db_path)
        if parent:
            os.makedirs(parent, exist_ok=True)
        return f"sqlite+aiosqlite:///{db_path}"
    
    def is_sqlite(self) -> bool:
        """Check if using SQLite"""
        return self.database_url.startswith("sqlite")
    
    def is_postgresql(self) -> bool:
        """Check if using PostgreSQL"""
        return "postgresql" in self.database_url

class DatabaseManager:
    """Advanced database manager with health monitoring"""
    
    def __init__(self):
        self.config = DatabaseConfig()
        self.engine: Optional[AsyncEngine] = None
        self.session_factory: Optional[async_sessionmaker] = None
        self._health_check_interval = 30  # seconds
        self._health_check_task: Optional[asyncio.Task] = None
        self._is_healthy = False
        
    async def initialize(self) -> None:
        """Initialize database connection and create tables"""
        try:
            logger.info(f"🔗 Initializing database: {self._mask_url(self.config.database_url)}")
            
            # Create engine with appropriate configuration
            engine_kwargs = {
                "echo": self.config.echo_sql,
                "future": True,
            }
            
            if self.config.is_sqlite():
                # SQLite-specific configuration
                engine_kwargs.update({
                    "poolclass": StaticPool,
                    "connect_args": {
                        "check_same_thread": False,
                        "timeout": 20,
                    }
                })
            else:
                # PostgreSQL configuration
                engine_kwargs.update({
                    "poolclass": QueuePool,
                    "pool_size": self.config.pool_size,
                    "max_overflow": self.config.max_overflow,
                    "pool_timeout": self.config.pool_timeout,
                    "pool_recycle": self.config.pool_recycle,
                })
            
            self.engine = create_async_engine(self.config.database_url, **engine_kwargs)
            
            # Configure SQLite for better performance
            if self.config.is_sqlite():
                self._configure_sqlite()
            
            # Create session factory
            self.session_factory = async_sessionmaker(
                bind=self.engine,
                class_=AsyncSession,
                expire_on_commit=False
            )
            
            # Create tables
            await self._create_tables()
            
            # Start health monitoring
            await self._start_health_monitoring()
            
            logger.info("✅ Database initialized successfully")
            
        except Exception as e:
            logger.error(f"❌ Database initialization failed: {e}")
            raise
    
    def _configure_sqlite(self):
        """Configure SQLite for optimal performance"""
        @event.listens_for(Engine, "connect")
        def set_sqlite_pragma(dbapi_connection, connection_record):
            if isinstance(dbapi_connection, sqlite3.Connection):
                cursor = dbapi_connection.cursor()
                # Enable WAL mode for better concurrency
                cursor.execute("PRAGMA journal_mode=WAL")
                # Increase cache size
                cursor.execute("PRAGMA cache_size=10000")
                # Enable foreign key constraints
                cursor.execute("PRAGMA foreign_keys=ON")
                # Optimize synchronization
                cursor.execute("PRAGMA synchronous=NORMAL")
                # Set timeout for busy database
                cursor.execute("PRAGMA busy_timeout=30000")
                cursor.close()
    
    async def _create_tables(self):
        """Create database tables"""
        try:
            async with self.engine.begin() as conn:
                await conn.run_sync(Base.metadata.create_all)
                # Simple auto-migration for newly added columns on existing tables
                try:
                    # SQLite
                    if self.config.is_sqlite():
                        res = await conn.exec_driver_sql("PRAGMA table_info(safety_content)")
                        rows = res.fetchall()
                        cols = {row[1] for row in rows}
                        if 'publish_at' not in cols:
                            await conn.exec_driver_sql("ALTER TABLE safety_content ADD COLUMN publish_at TIMESTAMP NULL")
                        if 'expires_at' not in cols:
                            await conn.exec_driver_sql("ALTER TABLE safety_content ADD COLUMN expires_at TIMESTAMP NULL")
                        if 'regions' not in cols:
                            # store as TEXT JSON string by default
                            await conn.exec_driver_sql("ALTER TABLE safety_content ADD COLUMN regions TEXT NOT NULL DEFAULT '[]'")
                    else:
                        # PostgreSQL (best-effort, safe if table exists)
                        await conn.exec_driver_sql("ALTER TABLE IF EXISTS safety_content ADD COLUMN IF NOT EXISTS publish_at TIMESTAMPTZ NULL")
                        await conn.exec_driver_sql("ALTER TABLE IF EXISTS safety_content ADD COLUMN IF NOT EXISTS expires_at TIMESTAMPTZ NULL")
                        await conn.exec_driver_sql("ALTER TABLE IF EXISTS safety_content ADD COLUMN IF NOT EXISTS regions JSONB NOT NULL DEFAULT '[]'")
                except Exception as mig_err:
                    logger.warning(f"⚠️ Auto-migration skipped/failed: {mig_err}")
            logger.info("📋 Database tables created/verified")
        except Exception as e:
            logger.error(f"❌ Failed to create tables: {e}")
            raise
    
    async def _start_health_monitoring(self):
        """Start background health monitoring"""
        if self._health_check_task:
            self._health_check_task.cancel()
        
        self._health_check_task = asyncio.create_task(self._health_monitor())
        logger.info("💓 Database health monitoring started")
    
    async def _health_monitor(self):
        """Background health monitoring task"""
        while True:
            try:
                await asyncio.sleep(self._health_check_interval)
                await self.health_check()
            except asyncio.CancelledError:
                break
            except Exception as e:
                logger.error(f"Health check failed: {e}")
                self._is_healthy = False
    
    async def health_check(self) -> Dict[str, Any]:
        """Perform comprehensive health check"""
        start_time = asyncio.get_event_loop().time()
        
        try:
            async with self.get_session() as session:
                # Test basic connectivity
                result = await session.execute(text("SELECT 1"))
                result.scalar()
                
                # Test table access
                await session.execute(text("SELECT COUNT(*) FROM users"))
                
                response_time = (asyncio.get_event_loop().time() - start_time) * 1000
                
                self._is_healthy = True
                
                return {
                    "status": "healthy",
                    "response_time_ms": round(response_time, 2),
                    "database_type": "sqlite" if self.config.is_sqlite() else "postgresql",
                    "pool_size": self.engine.pool.size() if hasattr(self.engine.pool, 'size') else None,
                    "checked_out": self.engine.pool.checkedout() if hasattr(self.engine.pool, 'checkedout') else None,
                }
                
        except Exception as e:
            self._is_healthy = False
            return {
                "status": "unhealthy",
                "error": str(e),
                "database_type": "sqlite" if self.config.is_sqlite() else "postgresql",
            }
    
    @asynccontextmanager
    async def get_session(self) -> AsyncGenerator[AsyncSession, None]:
        """Get database session with automatic cleanup"""
        if not self.session_factory:
            raise RuntimeError("Database not initialized")
        
        async with self.session_factory() as session:
            try:
                yield session
            except Exception:
                await session.rollback()
                raise
            finally:
                await session.close()
    
    async def get_session_direct(self) -> AsyncSession:
        """Get database session (manual management)"""
        if not self.session_factory:
            raise RuntimeError("Database not initialized")
        return self.session_factory()
    
    async def close(self):
        """Close database connections"""
        if self._health_check_task:
            self._health_check_task.cancel()
            try:
                await self._health_check_task
            except asyncio.CancelledError:
                pass
        
        if self.engine:
            await self.engine.dispose()
            logger.info("🔌 Database connections closed")
    
    def is_healthy(self) -> bool:
        """Check if database is healthy"""
        return self._is_healthy
    
    def _mask_url(self, url: str) -> str:
        """Mask sensitive information in database URL"""
        if "://" not in url:
            return url
        
        parts = url.split("://")
        if len(parts) != 2:
            return url
        
        scheme = parts[0]
        rest = parts[1]
        
        if "@" in rest:
            auth_part, host_part = rest.split("@", 1)
            if ":" in auth_part:
                user, _ = auth_part.split(":", 1)
                masked_auth = f"{user}:***"
            else:
                masked_auth = f"{auth_part}:***"
            return f"{scheme}://{masked_auth}@{host_part}"
        
        return url

# Global database manager instance
db_manager = DatabaseManager()

# Dependency for FastAPI
async def get_db_session() -> AsyncGenerator[AsyncSession, None]:
    """FastAPI dependency for database sessions"""
    async with db_manager.get_session() as session:
        yield session

# Alias for compatibility
get_db = get_db_session

# Utility functions
async def init_database():
    """Initialize database (called at startup)"""
    await db_manager.initialize()

async def close_database():
    """Close database (called at shutdown)"""
    await db_manager.close()

async def get_db_health() -> Dict[str, Any]:
    """Get database health status"""
    return await db_manager.health_check()
