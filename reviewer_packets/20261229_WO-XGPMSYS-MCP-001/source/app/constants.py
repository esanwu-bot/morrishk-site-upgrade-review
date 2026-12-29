FUNCTION_STATUSES = ["未实现", "开发中", "待测试", "已实现", "已验收", "暂停"]
PRIORITIES = ["P0", "P1", "P2", "P3"]
PROJECT_STATUSES = ["规划中", "进行中", "暂停", "已完成", "已归档"]
MODULE_STATUSES = ["启用", "停用"]
WORK_ORDER_TYPES = ["开发", "修复", "优化", "测试", "部署"]
WORK_ORDER_STATUSES = ["待处理", "进行中", "待审核", "待验收", "已完成", "阻塞", "取消"]
OWNER_ACCEPTANCE_STATUSES = [
    "NOT_SUBMITTED",
    "PENDING",
    "OWNER_ACCEPTED",
    "OWNER_ACCEPTED_WITH_DISCLOSURE",
    "OWNER_REJECTED",
]
OWNER_ACCEPTANCE_LABELS = {
    "NOT_SUBMITTED": "未提交验收",
    "PENDING": "待 Owner 验收",
    "OWNER_ACCEPTED": "Owner 已验收",
    "OWNER_ACCEPTED_WITH_DISCLOSURE": "Owner 带披露验收",
    "OWNER_REJECTED": "Owner 验收不通过",
}
FUNCTION_STATUS_WEIGHTS = {
    "未实现": 0,
    "开发中": 30,
    "待测试": 60,
    "已实现": 80,
    "已验收": 100,
    "暂停": 0,
}
ROLE_DEFINITIONS = {
    "admin": "系统管理员",
    "manager": "项目经理",
    "developer": "开发/执行",
    "viewer": "只读成员",
    "mcp_reader": "MCP 只读接入",
    "mcp_writer": "MCP 同步写入",
}
ROLE_PERMISSIONS = {
    "admin": ["*"],
    "manager": ["project.manage", "function.manage", "work_order.manage", "work_order.execute", "user.read"],
    "developer": ["work_order.execute", "user.read"],
    "viewer": ["user.read"],
    "mcp_reader": ["mcp.read"],
    "mcp_writer": ["mcp.read", "mcp.sync_import"],
}