"""
User and Role models.

Manages user authentication, authorization, and RBAC.
"""
from sqlalchemy import Column, Integer, String, Text, DateTime, Boolean, Enum as SQLEnum
from sqlalchemy.orm import relationship
from datetime import datetime
import enum
from ..core.database import Base


class UserRole(str, enum.Enum):
    """User roles in the GRC platform."""
    ADMIN = "admin"  # Full system access
    GRC_MANAGER = "grc_manager"  # Manage frameworks, audits, findings
    AUDITOR = "auditor"  # Conduct audits, view findings
    CONTROL_OWNER = "control_owner"  # Own specific controls/findings
    VIEWER = "viewer"  # Read-only access
    EXTERNAL_AUDITOR = "external_auditor"  # Limited external audit access


class User(Base):
    """
    User entity for authentication and authorization.
    
    Supports RBAC with role-based permissions.
    """
    __tablename__ = "users"
    
    id = Column(Integer, primary_key=True, index=True)
    email = Column(String(255), unique=True, nullable=False, index=True)
    username = Column(String(100), unique=True, nullable=False, index=True)
    full_name = Column(String(255), nullable=False)
    
    # Authentication
    password_hash = Column(String(255))  # Hashed password (bcrypt/argon2)
    is_active = Column(Boolean, default=True)
    is_verified = Column(Boolean, default=False)
    last_login = Column(DateTime)
    failed_login_attempts = Column(Integer, default=0)
    locked_until = Column(DateTime)  # Account lockout
    
    # Profile
    job_title = Column(String(255))
    department = Column(String(255))
    phone = Column(String(50))
    timezone = Column(String(50), default="UTC")
    
    # Authorization
    role = Column(SQLEnum(UserRole), default=UserRole.VIEWER)
    permissions = Column(Text)  # JSON array of permission strings
    
    # SSO integration
    sso_provider = Column(String(100))  # e.g., "okta", "azure_ad", "google"
    sso_subject_id = Column(String(255))  # External ID from IdP
    
    # Compliance assignments
    assigned_controls = Column(Text)  # JSON array of control IDs owned
    assigned_findings = Column(Text)  # JSON array of finding IDs owned
    
    # Audit trail
    created_by = Column(Integer, ForeignKey("users.id"))
    created_at = Column(DateTime, default=datetime.utcnow)
    updated_at = Column(DateTime, default=datetime.utcnow, onupdate=datetime.utcnow)
    
    # Relationships
    owned_findings = relationship("Finding", foreign_keys="Finding.owner_id")
    action_plans_owned = relationship("ActionPlan", foreign_keys="ActionPlan.owner_id")
    action_plans_approved = relationship("ActionPlan", foreign_keys="ActionPlan.approved_by")
    
    def __repr__(self):
        return f"<User(id={self.id}, username='{self.username}', role='{self.role.value}')>"


class AuditLog(Base):
    """
    Immutable audit log for compliance and security.
    
    Records all significant actions in the system.
    """
    __tablename__ = "audit_logs"
    
    id = Column(Integer, primary_key=True, index=True)
    
    # Actor
    user_id = Column(Integer, ForeignKey("users.id"), index=True)
    user_email = Column(String(255))  # Denormalized for easier querying
    
    # Action details
    action = Column(String(100), nullable=False)  # e.g., "CREATE", "UPDATE", "DELETE"
    entity_type = Column(String(100), nullable=False)  # e.g., "finding", "control", "audit"
    entity_id = Column(Integer)
    
    # Change details
    old_values = Column(Text)  # JSON of previous state
    new_values = Column(Text)  # JSON of new state
    change_summary = Column(Text)  # Human-readable summary
    
    # Context
    ip_address = Column(String(45))
    user_agent = Column(String(500))
    session_id = Column(String(100))
    
    # Timestamp (immutable)
    timestamp = Column(DateTime, default=datetime.utcnow, nullable=False, index=True)
    
    # Integrity
    is_system_action = Column(Boolean, default=False)
    signature = Column(String(255))  # HMAC signature for tamper detection
    
    # Relationships
    user = relationship("User")
    
    def __repr__(self):
        return f"<AuditLog(id={self.id}, action='{self.action}', entity='{self.entity_type}')>"


class Permission(Base):
    """
    Granular permissions for fine-grained access control.
    """
    __tablename__ = "permissions"
    
    id = Column(Integer, primary_key=True, index=True)
    name = Column(String(100), unique=True, nullable=False)  # e.g., "findings:read"
    description = Column(Text)
    category = Column(String(100))  # e.g., "findings", "audits", "frameworks"
    
    # Hierarchy
    parent_permission_id = Column(Integer, ForeignKey("permissions.id"))
    
    # Role mapping
    roles = Column(Text)  # JSON array of roles that have this permission
    
    created_at = Column(DateTime, default=datetime.utcnow)
    
    def __repr__(self):
        return f"<Permission(id={self.id}, name='{self.name}')>"
