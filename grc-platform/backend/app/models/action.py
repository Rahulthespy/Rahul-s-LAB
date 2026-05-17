"""
ActionPlan and Task models.

Manages corrective and preventive actions (CAPA) for findings.
"""
from sqlalchemy import Column, Integer, String, Text, Date, DateTime, ForeignKey, Boolean, Enum as SQLEnum
from sqlalchemy.orm import relationship
from datetime import datetime
import enum
from ..core.database import Base


class TaskStatus(str, enum.Enum):
    """Status of a task."""
    NOT_STARTED = "not_started"
    IN_PROGRESS = "in_progress"
    BLOCKED = "blocked"
    COMPLETED = "completed"
    CANCELLED = "cancelled"


class ActionType(str, enum.Enum):
    """Types of actions."""
    CORRECTIVE = "corrective"  # Fix existing issue
    PREVENTIVE = "preventive"  # Prevent potential issue
    REMEDIATION = "remediation"  # Remediate finding
    EXCEPTION = "exception"  # Risk acceptance
    POLICY_UPDATE = "policy_update"
    TECHNICAL_FIX = "technical_fix"
    TRAINING = "training"
    PROCESS_CHANGE = "process_change"


class ActionPlan(Base):
    """
    Corrective and Preventive Action (CAPA) plan for a finding.
    
    Contains tasks to remediate findings and achieve compliance.
    """
    __tablename__ = "action_plans"
    
    id = Column(Integer, primary_key=True, index=True)
    action_plan_id = Column(String(100), unique=True, nullable=False, index=True)  # e.g., "AP-2024-001"
    finding_id = Column(Integer, ForeignKey("findings.id"), nullable=False, index=True)
    
    title = Column(String(500), nullable=False)
    description = Column(Text)
    action_type = Column(SQLEnum(ActionType), default=ActionType.CORRECTIVE)
    
    # Planning
    priority = Column(String(50))  # critical, high, medium, low
    target_date = Column(Date, nullable=False)
    estimated_effort = Column(String(100))  # e.g., "2 weeks", "5 story points"
    
    # Ownership
    owner_id = Column(Integer, ForeignKey("users.id"), nullable=False)
    stakeholders = Column(Text)  # JSON array of user IDs
    
    # Status tracking
    status = Column(String(50), default="not_started")
    progress_percentage = Column(Integer, default=0)
    completion_date = Column(Date)
    
    # Approval workflow
    requires_approval = Column(Boolean, default=False)
    approved_by = Column(Integer, ForeignKey("users.id"))
    approved_at = Column(DateTime)
    approval_notes = Column(Text)
    
    # Effectiveness
    effectiveness_review_date = Column(Date)
    effectiveness_status = Column(String(100))  # effective, partially_effective, ineffective
    effectiveness_notes = Column(Text)
    
    # Timestamps
    created_at = Column(DateTime, default=datetime.utcnow)
    updated_at = Column(DateTime, default=datetime.utcnow, onupdate=datetime.utcnow)
    
    # Relationships
    finding = relationship("Finding", back_populates="action_plans")
    owner = relationship("User", foreign_keys=[owner_id])
    approver = relationship("User", foreign_keys=[approved_by])
    tasks = relationship("Task", back_populates="action_plan", cascade="all, delete-orphan")
    
    def __repr__(self):
        return f"<ActionPlan(id={self.id}, action_plan_id='{self.action_plan_id}', status='{self.status}')>"


class Task(Base):
    """
    Individual task within an action plan.
    
    Granular work items that contribute to action plan completion.
    """
    __tablename__ = "tasks"
    
    id = Column(Integer, primary_key=True, index=True)
    action_plan_id = Column(Integer, ForeignKey("action_plans.id"), nullable=False, index=True)
    task_name = Column(String(500), nullable=False)
    description = Column(Text)
    
    # Assignment
    assignee_id = Column(Integer, ForeignKey("users.id"))
    
    # Scheduling
    due_date = Column(Date)
    start_date = Column(Date)
    
    # Status
    status = Column(SQLEnum(TaskStatus), default=TaskStatus.NOT_STARTED)
    completed_date = Column(DateTime)
    completion_notes = Column(Text)
    
    # Dependencies
    depends_on_task_ids = Column(Text)  # JSON array of task IDs
    is_blocking = Column(Boolean, default=False)  # Blocks other tasks
    
    # Effort tracking
    estimated_hours = Column(Integer)
    actual_hours = Column(Integer)
    
    # Timestamps
    created_at = Column(DateTime, default=datetime.utcnow)
    updated_at = Column(DateTime, default=datetime.utcnow, onupdate=datetime.utcnow)
    
    # Relationships
    action_plan = relationship("ActionPlan", back_populates="tasks")
    assignee = relationship("User", foreign_keys=[assignee_id])
    
    def __repr__(self):
        return f"<Task(id={self.id}, name='{self.task_name}', status='{self.status.value}')>"


class Reminder(Base):
    """
    Automated reminders for action plans and tasks.
    """
    __tablename__ = "reminders"
    
    id = Column(Integer, primary_key=True, index=True)
    entity_type = Column(String(50), nullable=False)  # action_plan, task, audit, finding
    entity_id = Column(Integer, nullable=False)
    user_id = Column(Integer, ForeignKey("users.id"), nullable=False)
    
    reminder_type = Column(String(50))  # email, slack, teams, in_app
    message = Column(Text, nullable=False)
    
    # Scheduling
    scheduled_for = Column(DateTime, nullable=False)
    sent_at = Column(DateTime)
    is_recurring = Column(Boolean, default=False)
    recurrence_interval = Column(Integer)  # Days between recurrences
    
    # Status
    is_sent = Column(Boolean, default=False)
    is_read = Column(Boolean, default=False)
    
    created_at = Column(DateTime, default=datetime.utcnow)
    
    # Relationships
    user = relationship("User")
    
    def __repr__(self):
        return f"<Reminder(id={self.id}, entity_type='{self.entity_type}', user_id={self.user_id})>"
