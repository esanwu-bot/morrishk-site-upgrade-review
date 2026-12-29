from datetime import date, datetime
from typing import Literal, Optional

from pydantic import BaseModel, ConfigDict, Field


class LoginRequest(BaseModel):
    username: str = Field(min_length=1, max_length=64)
    password: str = Field(min_length=1, max_length=128)


class UserCreate(BaseModel):
    username: str = Field(min_length=2, max_length=64)
    password: str = Field(min_length=6, max_length=128)
    display_name: str = Field(min_length=1, max_length=128)
    email: Optional[str] = None
    phone: Optional[str] = None
    role_codes: list[str] = Field(default_factory=lambda: ["viewer"])


class UserUpdate(BaseModel):
    display_name: Optional[str] = None
    email: Optional[str] = None
    phone: Optional[str] = None
    status: Optional[int] = None
    password: Optional[str] = Field(default=None, min_length=6, max_length=128)
    role_codes: Optional[list[str]] = None


class ProjectCreate(BaseModel):
    code: str = Field(min_length=2, max_length=64)
    name: str = Field(min_length=1, max_length=191)
    description: Optional[str] = None
    owner_id: Optional[int] = None
    status: str = "进行中"
    start_date: Optional[date] = None
    end_date: Optional[date] = None


class ProjectUpdate(BaseModel):
    name: Optional[str] = None
    description: Optional[str] = None
    owner_id: Optional[int] = None
    status: Optional[str] = None
    start_date: Optional[date] = None
    end_date: Optional[date] = None


class ModuleCreate(BaseModel):
    code: str = Field(min_length=2, max_length=64)
    name: str = Field(min_length=1, max_length=191)
    description: Optional[str] = None
    sort_order: int = 0
    status: str = "启用"


class ModuleUpdate(BaseModel):
    name: Optional[str] = None
    description: Optional[str] = None
    sort_order: Optional[int] = None
    status: Optional[str] = None


class FunctionPointCreate(BaseModel):
    project_id: int
    module_id: int
    function_code: str = Field(min_length=1, max_length=64)
    name: str = Field(min_length=1, max_length=255)
    description: Optional[str] = None
    priority: str = "P2"
    status: str = "未实现"
    in_contract: Optional[bool] = None
    acceptance_criteria: Optional[str] = None
    current_version: Optional[str] = None
    remarks: Optional[str] = None
    owner_confirmed: bool = False


class FunctionPointUpdate(BaseModel):
    project_id: Optional[int] = None
    module_id: Optional[int] = None
    name: Optional[str] = None
    description: Optional[str] = None
    priority: Optional[str] = None
    status: Optional[str] = None
    in_contract: Optional[bool] = None
    acceptance_criteria: Optional[str] = None
    current_version: Optional[str] = None
    remarks: Optional[str] = None
    owner_confirmed: Optional[bool] = None


class WorkOrderCreate(BaseModel):
    project_id: int
    module_id: Optional[int] = None
    title: str = Field(min_length=1, max_length=255)
    description: Optional[str] = None
    type: str = "开发"
    priority: str = "P2"
    executor_agent: Optional[str] = None
    owner_id: Optional[int] = None
    status: str = "待处理"
    plan_start_date: Optional[date] = None
    plan_end_date: Optional[date] = None
    actual_end_date: Optional[date] = None
    implementation_branch: Optional[str] = None
    commit_sha: Optional[str] = None
    test_result: Optional[str] = None
    reviewer_result: Optional[str] = None
    owner_acceptance_status: str = "NOT_SUBMITTED"
    owner_acceptance_note: Optional[str] = None
    function_ids: list[int] = Field(default_factory=list)


class WorkOrderUpdate(BaseModel):
    module_id: Optional[int] = None
    title: Optional[str] = None
    description: Optional[str] = None
    type: Optional[str] = None
    priority: Optional[str] = None
    executor_agent: Optional[str] = None
    owner_id: Optional[int] = None
    status: Optional[str] = None
    plan_start_date: Optional[date] = None
    plan_end_date: Optional[date] = None
    actual_end_date: Optional[date] = None
    implementation_branch: Optional[str] = None
    commit_sha: Optional[str] = None
    test_result: Optional[str] = None
    reviewer_result: Optional[str] = None
    owner_acceptance_status: Optional[str] = None
    owner_acceptance_note: Optional[str] = None
    function_ids: Optional[list[int]] = None


class WorkOrderLogCreate(BaseModel):
    note: str = Field(min_length=1)
    action: str = Field(default="comment", max_length=64)


class ProjectMemberCreate(BaseModel):
    user_id: int
    project_role: str = Field(default="成员", max_length=64)


class ProjectMemberUpdate(BaseModel):
    project_role: str = Field(min_length=1, max_length=64)


class McpSyncEvidence(BaseModel):
    """MCP 同步证据对象；只记录证据位置与校验值，不承载文件本体的任意读写。"""

    model_config = ConfigDict(extra="forbid")

    url: Optional[str] = Field(default=None, max_length=1024)
    sha256: Optional[str] = Field(default=None, pattern=r"^[0-9a-fA-F]{64}$")
    note: Optional[str] = None
    captured_at: Optional[datetime] = None


class McpSyncItem(BaseModel):
    """受控同步的功能点条目。

    禁止附带 owner_confirmed / owner_acceptance_* 等 Owner 决策字段；
    同步不得将功能点 evaluation_status 置为“已验收”。
    """

    model_config = ConfigDict(extra="forbid")

    entity: Literal["function_point"] = "function_point"
    project_code: str = Field(min_length=1, max_length=64)
    module_code: str = Field(min_length=1, max_length=64)
    function_code: str = Field(min_length=1, max_length=64)
    name: Optional[str] = Field(default=None, max_length=255)
    description: Optional[str] = None
    priority: Optional[str] = Field(default=None, max_length=16)
    source_status: Optional[str] = Field(default=None, max_length=512)
    evaluation_status: Optional[str] = Field(default=None, max_length=32)
    acceptance_criteria: Optional[str] = None
    current_version: Optional[str] = Field(default=None, max_length=64)
    in_contract: Optional[bool] = None
    source_file: Optional[str] = Field(default=None, max_length=255)
    source_section: Optional[str] = Field(default=None, max_length=191)
    remarks: Optional[str] = None
    evidence: Optional[McpSyncEvidence] = None


class McpSyncRequest(BaseModel):
    model_config = ConfigDict(extra="forbid")

    source: str = Field(min_length=1, max_length=128)
    agent: Optional[str] = Field(default=None, max_length=128)
    items: list[McpSyncItem] = Field(min_length=1, max_length=500)