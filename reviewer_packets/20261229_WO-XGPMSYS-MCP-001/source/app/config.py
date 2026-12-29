import os
from pathlib import Path

from dotenv import load_dotenv

BASE_DIR = Path(__file__).resolve().parent.parent
load_dotenv(BASE_DIR / ".env")


class Settings:
    app_name: str = "xgPmSys 贤戈项目管理系统"
    database_url: str = os.getenv(
        "XGPMS_DATABASE_URL",
        "mysql+pymysql://root:root@127.0.0.1:3306/xgpmsys?charset=utf8mb4",
    )
    secret_key: str = os.getenv("XGPMS_SECRET_KEY", "xgpm-local-dev-secret-change-in-production")
    token_expire_minutes: int = int(os.getenv("XGPMS_TOKEN_EXPIRE_MINUTES", "720"))
    upload_dir: Path = Path(os.getenv("XGPMS_UPLOAD_DIR", str(BASE_DIR / "uploads")))
    max_upload_bytes: int = int(os.getenv("XGPMS_MAX_UPLOAD_BYTES", str(20 * 1024 * 1024)))
    default_password: str = os.getenv("XGPMS_DEFAULT_PASSWORD", "XgPm@2026")
    mcp_reader_password: str = os.getenv("XGPMS_MCP_READER_PASSWORD", "change-me-mcp-reader-password")
    mcp_writer_password: str = os.getenv("XGPMS_MCP_WRITER_PASSWORD", "change-me-mcp-writer-password")
    cookie_name: str = "xgpmsys_token"


settings = Settings()
settings.upload_dir.mkdir(parents=True, exist_ok=True)
