from datetime import datetime

from sqlalchemy import (
    BigInteger,
    Boolean,
    Column,
    Date,
    DateTime,
    ForeignKey,
    Index,
    Integer,
    Numeric,
    String,
    Text,
    UniqueConstraint,
)
from sqlalchemy.orm import relationship

from .database import Base

TABLE_ARGS = {
    "mysql_engine": "InnoDB",
    "mysql_charset": "utf8mb4",
    "mysql_collate": "utf8mb4_unicode_ci",
}


def now():
    return datetime.now()


class SysUser(Base):
    __tablename__ = "sys_user"
    __table_args__ = (TABLE_ARGS,)

    id = Column(BigInteger, primary_key=True, autoincrement=True)
    username = Column(String(64), nullable=False, unique=True)
    password_hash = Column(String(255), nullable=False)
    display_name = Column(String(128), nullable=False)
    email = Column(String(191), nullable=True)
    phone = Column(String(32), nullable=True)
    status = Column(Integer, nullable=False, default=1, comment="1=启用, 0=禁用")
    last_login_at = Column(DateTime, nullable=True)
    created_at = Column(DateTime, nullable=False, default=now)
    updated_at = Column(DateTime, nullable=False, default=now, onupdate=now)


class SysRole(Base):
    __tablename__ = "sys_role"
    __table_args__ = (TABLE_ARGS,)

    id = Column(BigInteger, primary_key=True, autoincrement=True)
    code = Column(String(64), nullable=False, unique=True)
    name = Column(String(64), nullable=False)
    description = Column(String(255), nullable=True)
    created_at = Column(DateTime, nullable=False, default=now)
    updated_at = Column(DateTime, nullable=False, default=now, onupdate=now)


class SysUserRole(Base):
    __tablename__ = "sys_user_role"
    __table_args__ = (
        UniqueConstraint("user_id", "role_id", name="uq_user_role"),
        TABLE_ARGS,
    )

    id = Column(BigInteger, primary_key=True, autoincrement=True)
    user_id = Column(BigInteger, ForeignKey("sys_user.id", ondelete="CASCADE"), nullable=False)
    role_id = Column(BigInteger, ForeignKey("sys_role.id", ondelete="CASCADE"), nullable=False)
    created_at = Column(DateTime, nullable=False, default=now)


class Project(Base):
    __tablename__ = "project"
    __table_args__ = (TABLE_ARGS,)

    id = Column(BigInteger, primary_key=True, autoincrement=True)
    code = Column(String(64), nullable=False, unique=True)
    name = Column(String(191), nullable=False)
    description = Column(Text, nullable=True)
    owner_id = Column(BigInteger, ForeignKey("sys_user.id", ondelete="SET NULL"), nullable=True)
    status = Column(String(32), nullable=False, default="进行中")
    progress = Column(Numeric(5, 2), nullable=False, default=0)
    start_date = Column(Date, nullable=True)
    end_date = Column(Date, nullable=True)
    created_at = Column(DateTime, nullable=False, default=now)
    updated_at = Column(DateTime, nullable=False, default=now, onupdate=now)

    owner = relationship("SysUser", foreign_keys=[owner_id])
    modules = relationship("ProjectModule", back_populates="project", order_by="ProjectModule.sort_order")


class ProjectModule(Base):
    __tablename__ = "project_module"
    __table_args__ = (
        UniqueConstraint("project_id", "code", name="uq_project_module_code"),
        TABLE_ARGS,
    )

    id = Column(BigInteger, primary_key=True, autoincrement=True)
    project_id = Column(BigInteger, ForeignKey("project.id", ondelete="CASCADE"), nullable=False)
    code = Column(String(64), nullable=False)
    name = Column(String(191), nullable=False)
    description = Column(Text, nullable=True)
    sort_order = Column(Integer, nullable=False, default=0)
    status = Column(String(32), nullable=False, default="启用")
    created_at = Column(DateTime, nullable=False, default=now)
    updated_at = Column(DateTime, nullable=False, default=now, onupdate=now)

    project = relationship("Project", back_populates="modules")
    functions = relationship("FunctionPoint", back_populates="module")


class FunctionPoint(Base):
    __tablename__ = "function_point"
    __table_args__ = (
        UniqueConstraint("project_id", "function_code", name="uq_project_function_code"),
        Index("ix_function_module_status", "module_id", "status"),
        TABLE_ARGS,
    )

    id = Column(BigInteger, primary_key=True, autoincrement=True)
    project_id = Column(BigInteger, ForeignKey("project.id", ondelete="CASCADE"), nullable=False)
    module_id = Column(BigInteger, ForeignKey("project_module.id", ondelete="RESTRICT"), nullable=False)
    function_code = Column(String(64), nullable=False)
    name = Column(String(255), nullable=False)
    description = Column(Text, nullable=True)
    priority = Column(String(16), nullable=False, default="P2")
    status = Column(String(32), nullable=False, default="未实现")
    in_contract = Column(Boolean, nullable=True, default=None, comment="NULL=待确认")
    acceptance_criteria = Column(Text, nullable=True)
    current_version = Column(String(64), nullable=True)
    remarks = Column(Text, nullable=True)
    # 清单溯源字段：保留原状态原文、来源文件、章节与勾选状态
    source_status = Column(String(512), nullable=True)
    source_file = Column(String(255), nullable=True)
    source_section = Column(String(191), nullable=True)
    owner_confirmed = Column(Boolean, nullable=False, default=False)
    sort_order = Column(Integer, nullable=False, default=0)
    created_at = Column(DateTime, nullable=False, default=now)
    updated_at = Column(DateTime, nullable=False, default=now, onupdate=now)

    project = relationship("Project")
    module = relationship("ProjectModule", back_populates="functions")
    work_order_links = relationship("WorkOrderFunction", back_populates="function_point", cascade="all, delete-orphan")


class WorkOrder(Base):
    __tablename__ = "work_order"
    __table_args__ = (
        Index("ix_wo_project_status", "project_id", "status"),
        Index("ix_wo_owner_acceptance", "owner_acceptance_status"),
        TABLE_ARGS,
    )

    id = Column(BigInteger, primary_key=True, autoincrement=True)
    work_order_no = Column(String(64), nullable=False, unique=True)
    project_id = Column(BigInteger, ForeignKey("project.id", ondelete="RESTRICT"), nullable=False)
    module_id = Column(BigInteger, ForeignKey("project_module.id", ondelete="SET NULL"), nullable=True)
    title = Column(String(255), nullable=False)
    description = Column(Text, nullable=True)
    type = Column(String(32), nullable=False, default="开发")
    priority = Column(String(16), nullable=False, default="P2")
    executor_agent = Column(String(128), nullable=True)
    owner_id = Column(BigInteger, ForeignKey("sys_user.id", ondelete="SET NULL"), nullable=True)
    status = Column(String(32), nullable=False, default="待处理")
    plan_start_date = Column(Date, nullable=True)
    plan_end_date = Column(Date, nullable=True)
    actual_end_date = Column(Date, nullable=True)
    implementation_branch = Column(String(255), nullable=True)
    commit_sha = Column(String(64), nullable=True)
    test_result = Column(Text, nullable=True)
    reviewer_result = Column(String(512), nullable=True)
    owner_acceptance_status = Column(String(64), nullable=False, default="NOT_SUBMITTED")
    owner_acceptance_note = Column(String(512), nullable=True)
    owner_accepted_at = Column(DateTime, nullable=True)
    created_by = Column(BigInteger, ForeignKey("sys_user.id", ondelete="SET NULL"), nullable=True)
    created_at = Column(DateTime, nullable=False, default=now)
    updated_at = Column(DateTime, nullable=False, default=now, onupdate=now)

    project = relationship("Project")
    module = relationship("ProjectModule")
    owner = relationship("SysUser", foreign_keys=[owner_id])
    creator = relationship("SysUser", foreign_keys=[created_by])
    function_links = relationship("WorkOrderFunction", back_populates="work_order", cascade="all, delete-orphan")
    logs = relationship("WorkOrderLog", back_populates="work_order", cascade="all, delete-orphan", order_by="WorkOrderLog.id.desc()")
    attachments = relationship("WorkOrderAttachment", back_populates="work_order", cascade="all, delete-orphan", order_by="WorkOrderAttachment.id.desc()")
    reviews = relationship(
        "WorkOrderReviewRecord",
        back_populates="work_order",
        passive_deletes=True,
        order_by="WorkOrderReviewRecord.id.asc()",
    )
    review_history = relationship(
        "WorkOrderReviewHistory",
        back_populates="work_order",
        passive_deletes=True,
        order_by="WorkOrderReviewHistory.id.asc()",
    )


class WorkOrderFunction(Base):
    __tablename__ = "work_order_function"
    __table_args__ = (
        UniqueConstraint("work_order_id", "function_point_id", name="uq_work_order_function"),
        TABLE_ARGS,
    )

    id = Column(BigInteger, primary_key=True, autoincrement=True)
    work_order_id = Column(BigInteger, ForeignKey("work_order.id", ondelete="CASCADE"), nullable=False)
    function_point_id = Column(BigInteger, ForeignKey("function_point.id", ondelete="CASCADE"), nullable=False)
    created_at = Column(DateTime, nullable=False, default=now)

    work_order = relationship("WorkOrder", back_populates="function_links")
    function_point = relationship("FunctionPoint", back_populates="work_order_links")


class WorkOrderLog(Base):
    __tablename__ = "work_order_log"
    __table_args__ = (TABLE_ARGS,)

    id = Column(BigInteger, primary_key=True, autoincrement=True)
    work_order_id = Column(BigInteger, ForeignKey("work_order.id", ondelete="CASCADE"), nullable=False)
    action = Column(String(64), nullable=False, default="comment")
    from_status = Column(String(32), nullable=True)
    to_status = Column(String(32), nullable=True)
    operator_id = Column(BigInteger, ForeignKey("sys_user.id", ondelete="SET NULL"), nullable=True)
    operator_name = Column(String(128), nullable=True)
    note = Column(Text, nullable=True)
    created_at = Column(DateTime, nullable=False, default=now)

    work_order = relationship("WorkOrder", back_populates="logs")


class WorkOrderReviewRecord(Base):
    """Reviewer 审核记录：只追加，不提供普通更新或删除接口。"""

    __tablename__ = "work_order_review_record"
    __table_args__ = (
        Index("ix_wo_review_record_work_order", "work_order_id", "created_at"),
        TABLE_ARGS,
    )

    id = Column(BigInteger, primary_key=True, autoincrement=True)
    work_order_id = Column(BigInteger, ForeignKey("work_order.id", ondelete="RESTRICT"), nullable=False)
    reviewer_id = Column(BigInteger, ForeignKey("sys_user.id", ondelete="SET NULL"), nullable=True)
    reviewer_name = Column(String(128), nullable=False)
    conclusion = Column(String(32), nullable=False)
    comment = Column(Text, nullable=True)
    evidence_refs_json = Column(Text, nullable=True)
    created_at = Column(DateTime, nullable=False, default=now)

    work_order = relationship("WorkOrder", back_populates="reviews")


class WorkOrderReviewHistory(Base):
    """Owner 审核状态历史：保存提交、审核、Owner 决策的完整变更流水。"""

    __tablename__ = "work_order_review_history"
    __table_args__ = (
        Index("ix_wo_review_history_work_order", "work_order_id", "created_at"),
        TABLE_ARGS,
    )

    id = Column(BigInteger, primary_key=True, autoincrement=True)
    work_order_id = Column(BigInteger, ForeignKey("work_order.id", ondelete="RESTRICT"), nullable=False)
    action = Column(String(32), nullable=False)
    from_status = Column(String(64), nullable=True)
    to_status = Column(String(64), nullable=True)
    actor_type = Column(String(16), nullable=False)
    operator_id = Column(BigInteger, ForeignKey("sys_user.id", ondelete="SET NULL"), nullable=True)
    operator_name = Column(String(128), nullable=False)
    reason = Column(Text, nullable=True)
    evidence_refs_json = Column(Text, nullable=True)
    created_at = Column(DateTime, nullable=False, default=now)

    work_order = relationship("WorkOrder", back_populates="review_history")


class WorkOrderAttachment(Base):
    __tablename__ = "work_order_attachment"
    __table_args__ = (TABLE_ARGS,)

    id = Column(BigInteger, primary_key=True, autoincrement=True)
    work_order_id = Column(BigInteger, ForeignKey("work_order.id", ondelete="CASCADE"), nullable=False)
    filename = Column(String(255), nullable=False)
    storage_path = Column(String(512), nullable=False)
    content_type = Column(String(128), nullable=True)
    size_bytes = Column(BigInteger, nullable=False, default=0)
    sha256 = Column(String(64), nullable=True)
    category = Column(String(64), nullable=False, default="交付附件")
    description = Column(String(255), nullable=True)
    uploaded_by = Column(BigInteger, ForeignKey("sys_user.id", ondelete="SET NULL"), nullable=True)
    created_at = Column(DateTime, nullable=False, default=now)

    work_order = relationship("WorkOrder", back_populates="attachments")
    uploader = relationship("SysUser", foreign_keys=[uploaded_by])


class ProjectMember(Base):
    __tablename__ = "project_member"
    __table_args__ = (
        UniqueConstraint("project_id", "user_id", name="uq_project_member"),
        TABLE_ARGS,
    )

    id = Column(BigInteger, primary_key=True, autoincrement=True)
    project_id = Column(BigInteger, ForeignKey("project.id", ondelete="CASCADE"), nullable=False)
    user_id = Column(BigInteger, ForeignKey("sys_user.id", ondelete="CASCADE"), nullable=False)
    project_role = Column(String(64), nullable=False, default="成员")
    joined_at = Column(DateTime, nullable=False, default=now)

    project = relationship("Project")
    user = relationship("SysUser")


class SystemConfig(Base):
    __tablename__ = "system_config"
    __table_args__ = (TABLE_ARGS,)

    id = Column(BigInteger, primary_key=True, autoincrement=True)
    config_key = Column(String(128), nullable=False, unique=True)
    config_value = Column(Text, nullable=True)
    description = Column(String(255), nullable=True)
    updated_at = Column(DateTime, nullable=False, default=now, onupdate=now)


class McpSyncBatch(Base):
    """MCP 受控同步批次：保存幂等键、调用方与批次结果，不改变工单 Owner 验收结论。"""

    __tablename__ = "mcp_sync_batch"
    __table_args__ = (
        Index("ix_mcp_sync_batch_source", "source"),
        TABLE_ARGS,
    )

    id = Column(BigInteger, primary_key=True, autoincrement=True)
    batch_no = Column(String(64), nullable=False, unique=True)
    idempotency_key = Column(String(64), nullable=False, unique=True)
    source = Column(String(128), nullable=False)
    agent = Column(String(128), nullable=True)
    client_id = Column(String(128), nullable=True)
    operator_id = Column(BigInteger, ForeignKey("sys_user.id", ondelete="SET NULL"), nullable=True)
    operator_name = Column(String(128), nullable=True)
    item_count = Column(Integer, nullable=False, default=0)
    inserted_count = Column(Integer, nullable=False, default=0)
    updated_count = Column(Integer, nullable=False, default=0)
    skipped_count = Column(Integer, nullable=False, default=0)
    conflict_count = Column(Integer, nullable=False, default=0)
    request_sha256 = Column(String(64), nullable=False)
    summary_json = Column(Text, nullable=True)
    created_at = Column(DateTime, nullable=False, default=now)

    items = relationship(
        "McpSyncItem",
        back_populates="batch",
        cascade="all, delete-orphan",
        order_by="McpSyncItem.item_index",
    )


class McpSyncItem(Base):
    """MCP 同步明细：保留数据来源、原始状态、评估状态、证据与前后快照。"""

    __tablename__ = "mcp_sync_item"
    __table_args__ = (
        Index("ix_mcp_sync_item_batch", "batch_id"),
        Index("ix_mcp_sync_item_function_code", "project_code", "function_code"),
        TABLE_ARGS,
    )

    id = Column(BigInteger, primary_key=True, autoincrement=True)
    batch_id = Column(BigInteger, ForeignKey("mcp_sync_batch.id", ondelete="CASCADE"), nullable=False)
    item_index = Column(Integer, nullable=False, default=0)
    entity_type = Column(String(32), nullable=False, default="function_point")
    project_code = Column(String(64), nullable=False)
    module_code = Column(String(64), nullable=False)
    function_code = Column(String(64), nullable=False)
    function_point_id = Column(BigInteger, ForeignKey("function_point.id", ondelete="SET NULL"), nullable=True)
    action = Column(String(16), nullable=False)
    changed_fields_json = Column(Text, nullable=True)
    before_json = Column(Text, nullable=True)
    after_json = Column(Text, nullable=True)
    source = Column(String(128), nullable=False)
    source_status = Column(String(512), nullable=True)
    evaluation_status = Column(String(32), nullable=True)
    evidence_url = Column(String(1024), nullable=True)
    evidence_sha256 = Column(String(64), nullable=True)
    evidence_note = Column(Text, nullable=True)
    evidence_captured_at = Column(DateTime, nullable=True)
    created_at = Column(DateTime, nullable=False, default=now)

    batch = relationship("McpSyncBatch", back_populates="items")
