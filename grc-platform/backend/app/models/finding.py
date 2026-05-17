"""
Finding and FindingStatus models.

Tracks compliance gaps, vulnerabilities, and audit findings.
"""
from sqlalchemy import Column, Integer, String, Text, Date, DateTime, ForeignKey, Enum as SQLEnum, Boolean
from sqlalchemy.orm import relationship
from datetime import datetime
import enum
from ..core.database import Base


class FindingSeverity(str, enum.Enum):
    """Severity levels for findings."""
    CRITICAL = "critical"
    HIGH = "high"
    MEDIUM = "medium"
    LOW = "low"
    INFORMATIONAL = "informational"


class FindingStatus(str, enum.Enum):
    """Lifecycle status of a finding."""
    OPEN = "open"
    IN_PROGRESS = "in_progress"
    PENDING_REVIEW = "pending_review"
    ACCEPTED = "accepted"  # Risk accepted with exception
    REMEDIATED = "remediated"
    CLOSED = "closed"
    REOPENED = "reopened"


class FindingSource(str, enum.Enum):
    """Source of the finding."""
    INTERNAL_AUDIT = "internal_audit"
    EXTERNAL_AUDIT = "external_audit"
    AUTOMATED_SCAN = "automated_scan"
    VULNERABILITY_SCANNER = "vulnerability_scanner"
    PENETRATION_TEST = "penetration_test"
    INCIDENT_RESPONSE = "incident_response"
    MANUAL_ASSESSMENT = "manual_assessment"
    AI_PREDICTION = "ai_prediction"


class Finding(Base):
    """
    Compliance finding or gap identified during audits or scans.
    
    Links to controls, assets, and audits. Tracks remediation progress.
    """
    __tablename__ = "findings"
    
    id = Column(Integer, primary_key=True, index=True)
    finding_id = Column(String(100), unique=True, nullable=False, index=True)  # e.g., "FIND-2024-001"
    title = Column(String(500), nullable=False)
    description = Column(Text, nullable=False)
    severity = Column(SQLEnum(FindingSeverity), nullable=False)
    status = Column(SQLEnum(FindingStatus), default=FindingStatus.OPEN)
    source = Column(SQLEnum(FindingSource), nullable=False)
    
    # Control linkage
    control_id = Column(Integer, ForeignKey("controls.id"), index=True)
    
    # Audit linkage (if from an audit)
    audit_id = Column(Integer, ForeignKey("audits.id"), index=True)
    
    # Asset linkage (affected asset/system)
    asset_id = Column(Integer, ForeignKey("assets.id"), index=True)
    
    # Root cause analysis
    root_cause = Column(Text)
    evidence = Column(Text)  # Description of evidence supporting the finding
    
    # Remediation
    recommended_action = Column(Text)
    owner_id = Column(Integer, ForeignKey("users.id"))  # Person responsible
    due_date = Column(Date)
    remediation_date = Column(Date)  # When actually fixed
    closure_notes = Column(Text)
    
    # Impact assessment
    business_impact = Column(Text)
    affected_frameworks = Column(Text)  # JSON array of framework IDs impacted
    
    # Tracking
    recurrence_count = Column(Integer, default=0)  # How many times this has recurred
    parent_finding_id = Column(Integer, ForeignKey("findings.id"))  # For related findings
    is_exception = Column(Boolean, default=False)  # True if risk accepted
    exception_expiry = Column(Date)  # When exception expires
    
    # Timestamps
    detected_at = Column(DateTime, default=datetime.utcnow)
    created_at = Column(DateTime, default=datetime.utcnow)
    updated_at = Column(DateTime, default=datetime.utcnow, onupdate=datetime.utcnow)
    
    # Relationships
    control = relationship("Control", back_populates="findings")
    audit = relationship("Audit", back_populates="findings")
    asset = relationship("Asset", back_populates="findings")
    owner = relationship("User", foreign_keys=[owner_id])
    action_plans = relationship("ActionPlan", back_populates="finding", cascade="all, delete-orphan")
    child_findings = relationship("Finding", remote_side=[parent_finding_id])
    
    def __repr__(self):
        return f"<Finding(id={self.id}, finding_id='{self.finding_id}', severity='{self.severity.value}')>"


class FindingComment(Base):
    """
    Comments on findings for collaboration.
    """
    __tablename__ = "finding_comments"
    
    id = Column(Integer, primary_key=True, index=True)
    finding_id = Column(Integer, ForeignKey("findings.id"), nullable=False)
    user_id = Column(Integer, ForeignKey("users.id"), nullable=False)
    comment = Column(Text, nullable=False)
    is_internal = Column(Boolean, default=True)  # Not visible to external auditors
    created_at = Column(DateTime, default=datetime.utcnow)
    
    # Relationships
    finding = relationship("Finding")
    user = relationship("User")
    
    def __repr__(self):
        return f"<FindingComment(id={self.id}, finding_id={self.finding_id})>"
