"""
Agent Orchestrator
------------------
Manages all autonomous background agents using APScheduler.
Agents run on a schedule and are wired into FastAPI's lifespan.
"""

import logging
import asyncio
from datetime import datetime
from typing import Dict, Any, List, Optional

logger = logging.getLogger(__name__)

# Try APScheduler (optional dep)
try:
    from apscheduler.schedulers.asyncio import AsyncIOScheduler
    from apscheduler.triggers.interval import IntervalTrigger
    SCHEDULER_AVAILABLE = True
except ImportError:
    SCHEDULER_AVAILABLE = False
    logger.warning("APScheduler not installed. Agents will not run on schedule. "
                   "Install with: pip install apscheduler")


class AgentStatus:
    """Tracks the live status of a single agent."""
    def __init__(self, name: str):
        self.name = name
        self.enabled: bool = True
        self.status: str = "idle"      # idle | running | error | disabled
        self.last_run: Optional[str] = None
        self.last_success: Optional[str] = None
        self.last_error: Optional[str] = None
        self.run_count: int = 0
        self.error_count: int = 0
        self.logs: List[str] = []      # rolling last 50 lines

    def to_dict(self) -> Dict[str, Any]:
        return {
            "name": self.name,
            "enabled": self.enabled,
            "status": self.status,
            "last_run": self.last_run,
            "last_success": self.last_success,
            "last_error": self.last_error,
            "run_count": self.run_count,
            "error_count": self.error_count,
            "recent_logs": self.logs[-20:],
        }

    def log(self, message: str):
        entry = f"[{datetime.utcnow().strftime('%H:%M:%S')}] {message}"
        self.logs.append(entry)
        if len(self.logs) > 50:
            self.logs.pop(0)
        logger.info(f"[{self.name}] {message}")


class AgentOrchestrator:
    """
    Central orchestrator for all background agents.

    Usage (in main.py startup):
        await agent_orchestrator.start()

    Usage (in main.py shutdown):
        await agent_orchestrator.stop()
    """

    def __init__(self):
        self.scheduler = AsyncIOScheduler() if SCHEDULER_AVAILABLE else None
        self._statuses: Dict[str, AgentStatus] = {}
        self._running = False

    # ── Agent Status API ─────────────────────────────────────────────────────

    def _status(self, name: str) -> AgentStatus:
        if name not in self._statuses:
            self._statuses[name] = AgentStatus(name)
        return self._statuses[name]

    def get_all_statuses(self) -> Dict[str, Any]:
        return {k: v.to_dict() for k, v in self._statuses.items()}

    def get_agent_status(self, name: str) -> Optional[Dict[str, Any]]:
        st = self._statuses.get(name)
        return st.to_dict() if st else None

    def enable_agent(self, name: str):
        self._status(name).enabled = True

    def disable_agent(self, name: str):
        s = self._status(name)
        s.enabled = False
        s.status = "disabled"

    # ── Agent Runner Wrapper ─────────────────────────────────────────────────

    async def _run_agent(self, name: str, coro):
        """Wraps any agent coroutine with status tracking and error handling."""
        st = self._status(name)
        if not st.enabled:
            return
        if st.status == "running":
            st.log("Skipped — previous run still in progress")
            return

        st.status = "running"
        st.last_run = datetime.utcnow().isoformat()
        st.run_count += 1
        st.log(f"Starting run #{st.run_count}")

        try:
            await coro(st)
            st.status = "idle"
            st.last_success = datetime.utcnow().isoformat()
            st.log("Completed successfully")
        except Exception as exc:
            st.status = "error"
            st.last_error = str(exc)
            st.error_count += 1
            st.log(f"ERROR: {exc}")
            logger.exception(f"Agent [{name}] crashed")

    # ── Agent Definitions ────────────────────────────────────────────────────

    async def _run_data_fetch_agent(self, st: AgentStatus):
        from .data_fetch_agent import run as _run
        await _run(st)

    async def _run_prediction_agent(self, st: AgentStatus):
        from .prediction_agent import run as _run
        await _run(st)

    async def _run_alert_agent(self, st: AgentStatus):
        from .alert_agent import run as _run
        await _run(st)

    async def _run_model_health_agent(self, st: AgentStatus):
        from .model_health_agent import run as _run
        await _run(st)

    async def _run_response_coordinator(self, st: AgentStatus):
        from .response_coordinator import run as _run
        await _run(st)

    # ── Schedule Wrappers ────────────────────────────────────────────────────

    async def _sched_data_fetch(self):
        await self._run_agent("DataFetchAgent", self._run_data_fetch_agent)

    async def _sched_prediction(self):
        await self._run_agent("PredictionAgent", self._run_prediction_agent)

    async def _sched_alert(self):
        await self._run_agent("AlertAgent", self._run_alert_agent)

    async def _sched_model_health(self):
        await self._run_agent("ModelHealthAgent", self._run_model_health_agent)

    async def _sched_response_coordinator(self):
        await self._run_agent("ResponseCoordinatorAgent", self._run_response_coordinator)

    # ── Lifecycle ────────────────────────────────────────────────────────────

    async def _startup_pipeline(self):
        """
        Runs all agents once on startup in dependency order:
        1. DataFetch     — must run first (populates weather/quake/fire cache)
        2. Prediction    — needs DataFetch cache
        3. Alert         — needs Prediction results
        4. ResponseCoord — needs Prediction results (critical events only)
        5. ModelHealth   — independent, runs in parallel with the above
        """
        logger.info("🚀 Running startup agent pipeline...")

        # Step 1 — DataFetch (block until done so cache is ready)
        await self._run_agent("DataFetchAgent", self._run_data_fetch_agent)

        # Step 2 — Prediction (now cache is ready)
        await self._run_agent("PredictionAgent", self._run_prediction_agent)

        # Step 3 — Alert + ResponseCoordinator (both depend on prediction results)
        await asyncio.gather(
            self._run_agent("AlertAgent", self._run_alert_agent),
            self._run_agent("ResponseCoordinatorAgent", self._run_response_coordinator),
        )

        # Step 4 — ModelHealth (independent — checks model files on disk)
        await self._run_agent("ModelHealthAgent", self._run_model_health_agent)

        logger.info("✅ Startup agent pipeline complete")

    async def start(self):
        """Start all scheduled agents and run startup pipeline."""
        if self._running:
            return
        self._running = True

        # Init statuses so the API returns all 5 agents immediately
        for name in ["DataFetchAgent", "PredictionAgent", "AlertAgent",
                     "ModelHealthAgent", "ResponseCoordinatorAgent"]:
            self._status(name)

        if not SCHEDULER_AVAILABLE:
            logger.warning("APScheduler unavailable — agents will only run on manual trigger")
            # Still run the startup pipeline so data is fetched at least once
            asyncio.create_task(self._startup_pipeline())
            return

        # ── Schedule recurring jobs ───────────────────────────────────────────

        # DataFetch every 10 min
        self.scheduler.add_job(
            self._sched_data_fetch,
            trigger=IntervalTrigger(minutes=10),
            id="data_fetch",
            max_instances=1,
            replace_existing=True,
        )
        # Prediction every 15 min (offset 2 min after DataFetch)
        self.scheduler.add_job(
            self._sched_prediction,
            trigger=IntervalTrigger(minutes=15),
            id="prediction",
            max_instances=1,
            replace_existing=True,
        )
        # Alert every 15 min (offset 3 min after DataFetch — runs after Prediction)
        self.scheduler.add_job(
            self._sched_alert,
            trigger=IntervalTrigger(minutes=15),
            id="alert",
            max_instances=1,
            replace_existing=True,
        )
        # ModelHealth every 24 hours
        self.scheduler.add_job(
            self._sched_model_health,
            trigger=IntervalTrigger(hours=24),
            id="model_health",
            max_instances=1,
            replace_existing=True,
        )
        # ResponseCoordinator every 30 min
        self.scheduler.add_job(
            self._sched_response_coordinator,
            trigger=IntervalTrigger(minutes=30),
            id="response_coord",
            max_instances=1,
            replace_existing=True,
        )

        self.scheduler.start()
        logger.info("✅ Agent Orchestrator started — 5 agents scheduled")

        # Run startup pipeline in background (DataFetch → Prediction → Alert → RC → ModelHealth)
        asyncio.create_task(self._startup_pipeline())

    async def stop(self):
        """Stop all agents."""
        self._running = False
        if self.scheduler and self.scheduler.running:
            self.scheduler.shutdown(wait=False)
        logger.info("🛑 Agent Orchestrator stopped")

    async def trigger_agent(self, name: str) -> Dict[str, Any]:
        """
        Manually trigger a specific agent by name.
        For chained agents (Prediction/Alert/ResponseCoord), also runs
        the downstream agents so results propagate correctly.
        """
        agent_map = {
            "DataFetchAgent": self._sched_data_fetch,
            "PredictionAgent": self._sched_prediction,
            "AlertAgent": self._sched_alert,
            "ModelHealthAgent": self._sched_model_health,
            "ResponseCoordinatorAgent": self._sched_response_coordinator,
        }
        fn = agent_map.get(name)
        if not fn:
            return {"error": f"Unknown agent: {name}"}

        # For DataFetch — also chain Prediction → Alert → ResponseCoord afterwards
        if name == "DataFetchAgent":
            async def _pipeline():
                await fn()
                await self._run_agent("PredictionAgent", self._run_prediction_agent)
                await asyncio.gather(
                    self._run_agent("AlertAgent", self._run_alert_agent),
                    self._run_agent("ResponseCoordinatorAgent", self._run_response_coordinator),
                )
            asyncio.create_task(_pipeline())
        else:
            asyncio.create_task(fn())

        return {"triggered": name, "timestamp": datetime.utcnow().isoformat()}


# Global singleton
agent_orchestrator = AgentOrchestrator()
