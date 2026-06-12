from pydantic import BaseModel


class AdminSummaryResponse(BaseModel):
    total_payroll: float
    active_employees: int
    pending_actions: int
    system_uptime: str


class RoleDistributionItem(BaseModel):
    role: str
    count: int
    percentage: float


class RoleDistributionResponse(BaseModel):
    total_active: int
    roles: list[RoleDistributionItem]