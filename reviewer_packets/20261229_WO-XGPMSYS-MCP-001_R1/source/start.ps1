$ErrorActionPreference = "Stop"
Set-Location $PSScriptRoot

$python = Join-Path $PSScriptRoot ".venv\Scripts\python.exe"
if (-not (Test-Path $python)) {
    Write-Host "[xgPmSys] 创建 Python 虚拟环境并安装依赖..."
    python -m venv .venv
    & $python -m pip install --upgrade pip
    & $python -m pip install -r requirements.txt
}

Write-Host "[xgPmSys] 初始化数据库与基础账号（幂等）..."
& $python scripts\init_db.py

Write-Host "[xgPmSys] 导入三份功能清单（幂等）..."
& $python scripts\import_seed.py

Write-Host "[xgPmSys] 启动服务： http://127.0.0.1:8000/ （API 文档：/docs）"
& $python -m uvicorn app.main:app --host 127.0.0.1 --port 8000