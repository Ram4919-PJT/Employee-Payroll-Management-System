from fastapi import FastAPI, Request
from fastapi.middleware.cors import CORSMiddleware
from contextlib import asynccontextmanager
from sqlmodel import SQLModel
import time

from app.logger import log
from app.database import engine
from app.routers import Attendence, Department, Employee, LeaveApplication, Payroll, auth, Auditlog,Dashboard



logger = log()


@asynccontextmanager
async def lifespan(project: FastAPI):
    logger.info("Starting up the Employee Payroll Management System...")

    async with engine.begin() as conn:
        await conn.run_sync(SQLModel.metadata.create_all)

    logger.info("Database tables checked/created successfully.")

    yield

    logger.info("Shutting down the Employee Payroll Management System...")


project = FastAPI(
    title="Employee Payroll Management System",
    lifespan=lifespan
)


project.add_middleware(
    CORSMiddleware,
    allow_origins=[
        "http://localhost:5173",
        "http://127.0.0.1:5173"
    ],
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)


@project.middleware("http")
async def add_logger(request: Request, call_next):
    start_time = time.time()

    logger.info(f"Request Started: {request.method} {request.url.path}")

    try:
        response = await call_next(request)

    except Exception as e:
        logger.error(
            f"Unhandled Error: {request.method} {request.url.path} - {str(e)}"
        )
        raise

    process_time = time.time() - start_time

    logger.info(
        f"Request Completed: {request.method} {request.url.path} "
        f"Status: {response.status_code} "
        f"Time: {process_time:.4f}s"
    )

    return response


project.include_router(auth.router)
project.include_router(Employee.router)
project.include_router(Department.router)
project.include_router(Attendence.router)
project.include_router(LeaveApplication.router)
project.include_router(Payroll.router)
project.include_router(Auditlog.router)
project.include_router(Dashboard.router)


@project.get("/")
async def root():
    return {"Server": "I am Ready to Serve You!"}