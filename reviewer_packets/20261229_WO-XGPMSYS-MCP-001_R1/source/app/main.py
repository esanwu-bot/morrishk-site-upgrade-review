from pathlib import Path

from fastapi import FastAPI, Request
from fastapi.exceptions import RequestValidationError
from fastapi.responses import FileResponse, JSONResponse
from fastapi.staticfiles import StaticFiles
from sqlalchemy.exc import IntegrityError

from .config import settings
from .routers import auth, functions, mcp, meta, modules, projects, users, work_orders

BASE_DIR = Path(__file__).resolve().parent
STATIC_DIR = BASE_DIR / "static"

app = FastAPI(title=settings.app_name, version="1.0.0")

app.include_router(meta.router)
app.include_router(auth.router)
app.include_router(projects.router)
app.include_router(modules.router)
app.include_router(functions.router)
app.include_router(work_orders.router)
app.include_router(users.router)
app.include_router(mcp.router)

app.mount("/static", StaticFiles(directory=str(STATIC_DIR)), name="static")


@app.exception_handler(IntegrityError)
async def integrity_error_handler(request: Request, exc: IntegrityError):
    return JSONResponse(status_code=409, content={"detail": "数据冲突：编号/名称唯一约束或关联约束不满足"})


@app.exception_handler(RequestValidationError)
async def validation_error_handler(request: Request, exc: RequestValidationError):
    return JSONResponse(status_code=422, content={"detail": "请求参数校验失败", "errors": exc.errors()})


@app.get("/")
def index():
    return FileResponse(STATIC_DIR / "index.html")


@app.get("/favicon.ico")
def favicon():
    return JSONResponse(status_code=204, content=None)