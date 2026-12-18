from fastapi import FastAPI

from app.core.logging import setup_logging
from app.routers import patient_router

setup_logging()

app = FastAPI(title="Hospital Management System")
app.include_router(patient_router.router)
