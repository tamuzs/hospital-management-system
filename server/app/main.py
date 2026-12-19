from fastapi import FastAPI

from app.core.logging import setup_logging
from app.routers import (
    auth_router,
    medication_router,
    patient_router,
    staff_router,
    vitals_router,
)

setup_logging()

# Entry point: creates the FastAPI app and registers every router.
app = FastAPI(title="Hospital Management System")
app.include_router(auth_router.router)
app.include_router(staff_router.router)
app.include_router(patient_router.router)
app.include_router(vitals_router.router)
app.include_router(medication_router.router)
