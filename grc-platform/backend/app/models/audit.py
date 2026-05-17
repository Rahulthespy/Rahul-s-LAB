"""
Audit and AuditScope models.

Manages internal and external audit cycles, scopes, and scheduling.
"""
from sqlalchemy import Column, Integer, String, Text, Date, DateTime, ForeignKey, Boolean, Enum as SQLEnum
from sqlalchemy.orm import relationship
from datetime import datetime
import enum
from ..core.database import Base


class AuditType(str, enum.Enum):
    """Types of audits."""
    INTERNAL = "internal"
    EXTERNAL = "external"
    SURVEILLANCE = "surveillance"
    RECERTIFICATION = "recertification"
    SPECIAL = "special"


class AuditStatus(str, enum.Enum):
    """Status of an audit."""
    PLANNED = "planned"
    IN_PROGRESS = "in_progress"
    COMPLETED = "completed"
    CANCELLED = "cancelled"


class Audit(Base):
    """
    Audit entity representing an audit cycle.
    
    Tracks internal and external audits with their timelines and outcomes.
    """
    __tablename__ = "audits"
    
    id = Column(Integer, primary_key=True, index=True)
    audit_name = Column(String(255), nullable=False)
    audit_type = Column(SQLEnum(AuditType), nullable=False)
    status = Column(SQLEnum(AuditStatus), default=AuditStatus.PLANNED)
    framework_id = Column(Integer, ForeignKey("frameworks.id"))  # Primary framework for this audit
    scope_description = Column(Text)
    auditor_name = Column(String(255))
    auditor_organization = Column(String(255))  # External audit firm name
    period_start = Column(Date, nullable=False)
    period_end = Column(Date, nullable=False)
    planned_start = Column(Date)
    planned_end = Column(Date)
    actual_start = Column(Date)
    actual_end = Column(Date)
    findings_count = Column(Integer, default=0)
    critical_findings = Column(Integer, default=0)
    high_findings = Column(Integer, default=0)
    medium_findings = Column(Integer, default=0)
    low_findings = Column(Integer, default=0)
    overall_result = Column(String(100))  # e.g., "Pass", "Fail", "Conditional Pass"
    report_url = Column(Text)  # Link to audit report in object storage
    notes = Column(Text)
    created_at = Column(DateTime, default=datetime.utcnow)
    updated_at = Column(DateTime, default=datetime.utcnow, onupdate=datetime.utcnow)
    
    # Relationships
    framework = relationship("Framework")
    scopes = relationship("AuditScope", back_populates="audit", cascade="all, delete-orphan")
    findings = relationship("Finding", back_populates="audit", cascade="all, delete-orphan")
    
    def __repr__(self):
        return f"<Audit(id={self.id}, name='{self.audit_name}', type='{self.audit_type.value}')>"


class AuditScope(Base):
    """
    Specific scope within an audit.
    
    Defines organizational units, systems, or locations covered by the audit.
    """
    __tablename__ = "audit_scopes"
    
    id = Column(Integer, primary_key=True, index=True)
    audit_id = Column(Integer, ForeignKey("audits.id"), nullable=False)
    scope_name = Column(String(255), nullable=False)
    description = Column(Text)
    organizational_unit = Column(String(255))  # e.g., "IT Department", "Payment Processing"
    systems_in_scope = Column(Text)  # JSON array of system names/IDs
    locations = Column(Text)  # JSON array of locations
    controls_in_scope = Column(Text)  # JSON array of control IDs
    is_active = Column(Boolean, default=True)
    created_at = Column(DateTime, default=datetime.utcnow)
    
    # Relationships
    audit = relationship("Audit", back_populates="scopes")
    
    def __repr__(self):
        return f"<AuditScope(id={self.id}, audit_id={self.audit_id}, name='{self.scope_name}')>"
