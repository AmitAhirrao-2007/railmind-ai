"""RailMind AI FastAPI backend starter."""

from typing import List, Optional

from fastapi import FastAPI
from fastapi.middleware.cors import CORSMiddleware
from pydantic import BaseModel, Field

app = FastAPI(
    title="RailMind AI API",
    description=(
        "Decision-support API for Indian Railways winter corridor operations "
        "(synthetic demo data; not affiliated with live Indian Railways feeds)."
    ),
    version="0.1.0",
)

app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)


class PredictETARequest(BaseModel):
    """Input payload for the Fog Mode ETA prediction endpoint."""

    train_id: str = Field(..., min_length=1, description="Train identifier, e.g. '12302'.")
    destination: str = Field(..., min_length=1, description="Destination station code or name.")
    fog_severity: float = Field(
        ...,
        ge=0.0,
        le=1.0,
        description="Normalized fog severity between 0.0 (clear) and 1.0 (dense fog).",
    )


class PredictETAResponse(BaseModel):
    """Response payload for the Fog Mode ETA placeholder endpoint."""

    train_id: str
    destination: str
    fog_severity: float
    predicted_delay_minutes: int
    confidence: float
    status: str
    is_synthetic_demo: bool = True
    note: str


class MaintenanceTaskInput(BaseModel):
    """Optional maintenance task definition for block optimization."""

    task_id: str
    corridor_section: str
    duration_minutes: int = Field(..., gt=0)
    priority: int = Field(default=1, ge=1, le=5)


class OptimizeBlocksRequest(BaseModel):
    """Input payload stub for Goutam's Google OR-Tools CP-SAT block optimizer."""

    corridor: str = Field(default="NDLS-CNB-PRYJ", description="Target rail corridor identifier.")
    planning_horizon_hours: int = Field(default=12, ge=1, le=72)
    fog_severity: float = Field(default=0.5, ge=0.0, le=1.0)
    tasks: Optional[List[MaintenanceTaskInput]] = None


class ScheduledBlockStub(BaseModel):
    """Placeholder scheduled maintenance block returned by the CP-SAT stub."""

    task_id: str
    corridor_section: str
    recommended_start_offset_minutes: int
    duration_minutes: int
    solver_status: str


class OptimizeBlocksResponse(BaseModel):
    """Response payload stub for Goutam's Google OR-Tools CP-SAT solver."""

    corridor: str
    solver_engine: str
    status: str
    scheduled_blocks: List[ScheduledBlockStub]
    is_synthetic_demo: bool = True
    note: str


@app.get("/")
def health_check() -> dict:
    """Health check endpoint."""
    return {
        "status": "ok",
        "service": "RailMind AI Backend",
        "version": "0.1.0",
        "is_synthetic_demo": True,
    }


@app.post("/predict-eta", response_model=PredictETAResponse)
def predict_eta(payload: PredictETARequest) -> PredictETAResponse:
    """Placeholder ETA delay prediction endpoint (Module A: XGBoost Fog Mode)."""
    estimated_delay = int(round(15 + payload.fog_severity * 135))
    return PredictETAResponse(
        train_id=payload.train_id,
        destination=payload.destination,
        fog_severity=payload.fog_severity,
        predicted_delay_minutes=estimated_delay,
        confidence=0.78,
        status="placeholder_prediction",
        note=(
            "Placeholder heuristic response for synthetic demo; "
            "replace with trained XGBoost model inference."
        ),
    )


@app.post("/optimize-blocks", response_model=OptimizeBlocksResponse)
def optimize_blocks(payload: OptimizeBlocksRequest) -> OptimizeBlocksResponse:
    """Stub endpoint for Module B (Goutam's Google OR-Tools CP-SAT solver)."""
    tasks = payload.tasks or [
        MaintenanceTaskInput(
            task_id="MT-001",
            corridor_section="GZB-ALJN",
            duration_minutes=90,
            priority=5,
        ),
        MaintenanceTaskInput(
            task_id="MT-002",
            corridor_section="TDL-CNB",
            duration_minutes=120,
            priority=4,
        ),
    ]

    offset = 30
    scheduled = []
    for task in tasks:
        scheduled.append(
            ScheduledBlockStub(
                task_id=task.task_id,
                corridor_section=task.corridor_section,
                recommended_start_offset_minutes=offset,
                duration_minutes=task.duration_minutes,
                solver_status="STUB_FEASIBLE",
            )
        )
        offset += task.duration_minutes + 15

    return OptimizeBlocksResponse(
        corridor=payload.corridor,
        solver_engine="Google OR-Tools CP-SAT (stub)",
        status="stub_ready_for_cpsat_integration",
        scheduled_blocks=scheduled,
        note=(
            "Stub response for Goutam's Google OR-Tools CP-SAT solver using synthetic demo data."
        ),
    )
