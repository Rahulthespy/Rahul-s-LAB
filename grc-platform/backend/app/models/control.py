"""
Control and ControlMapping models.

Stores individual controls from frameworks and their cross-mappings (ISO ↔ NIST ↔ ICS).
"""
from sqlalchemy import Column, Integer, String, Text, ForeignKey, Boolean, DateTime, Enum as SQLEnum
from sqlalchemy.orm import relationship
from datetime import datetime
import enum
from ..core.database import Base


class ControlCategory(str, enum.Enum):
    """Categories of security controls."""
    ACCESS_CONTROL = "access_control"
    CRYPTOGRAPHY = "cryptography"
    PHYSICAL_SECURITY = "physical_security"
    OPERATIONS_SECURITY = "operations_security"
    COMMUNICATIONS_SECURITY = "communications_security"
    SYSTEM_ACQUISITION = "system_acquisition"
    SUPPLIER_RELATIONSHIPS = "supplier_relationships"
    INCIDENT_MANAGEMENT = "incident_management"
    BUSINESS_CONTINUITY = "business_continuity"
    COMPLIANCE = "compliance"
    RISK_ASSESSMENT = "risk_assessment"
    DATA_PROTECTION = "data_protection"
    IDENTITY_MANAGEMENT = "identity_management"
    VULNERABILITY_MANAGEMENT = "vulnerability_management"


class Control(Base):
    """
    Individual control from a compliance framework.
    
    Examples: ISO 27001 Annex A controls, PCI DSS requirements, GDPR articles.
    """
    __tablename__ = "controls"
    
    id = Column(Integer, primary_key=True, index=True)
    framework_id = Column(Integer, ForeignKey("frameworks.id"), nullable=False)
    control_id = Column(String(100), nullable=False, index=True)  # e.g., "A.5.1", "PCI-DSS-1.1"
    title = Column(String(500), nullable=False)
    description = Column(Text)
    intent = Column(Text)  # What the control aims to achieve
    guidance = Column(Text)  # Implementation guidance
    testing_method = Column(Text)  # How to test this control
    category = Column(SQLEnum(ControlCategory))
    parent_control_id = Column(String(100))  # For hierarchical controls
    is_active = Column(Boolean, default=True)
    created_at = Column(DateTime, default=datetime.utcnow)
    updated_at = Column(DateTime, default=datetime.utcnow, onupdate=datetime.utcnow)
    
    # Relationships
    framework = relationship("Framework", back_populates="controls")
    mappings_from = relationship(
        "ControlMapping", 
        foreign_keys="ControlMapping.to_control_id",
        back_populates="to_control"
    )
    mappings_to = relationship(
        "ControlMapping",
        foreign_keys="ControlMapping.from_control_id",
        back_populates="from_control"
    )
    findings = relationship("Finding", back_populates="control", cascade="all, delete-orphan")
    
    __table_args__ = (
        # Unique constraint for control_id within a framework
        {'sqlite_autoincrement': True}
    )
    
    def __repr__(self):
        return f"<Control(id={self.id}, control_id='{self.control_id}', title='{self.title[:50]}...')>"


class MappingStrength(str, enum.Enum):
    """Strength of mapping between controls."""
    EXACT = "exact"  # Semantically equivalent
    STRONG = "strong"  # Highly related
    MODERATE = "moderate"  # Partially related
    WEAK = "weak"  # Loosely related


class ControlMapping(Base):
    """
    Cross-mapping between controls from different frameworks.
    
    Enables multi-framework compliance assessment (e.g., one control satisfying multiple frameworks).
    Maps ISO 27001 ↔ NIST CSF 2.0 ↔ NIST 800-53 ↔ ICS controls.
    """
    __tablename__ = "control_mappings"
    
    id = Column(Integer, primary_key=True, index=True)
    from_control_id = Column(Integer, ForeignKey("controls.id"), nullable=False)
    to_control_id = Column(Integer, ForeignKey("controls.id"), nullable=False)
    mapping_strength = Column(SQLEnum(MappingStrength), default=Moderate)
    rationale = Column(Text)  # Why these controls are mapped
    created_by = Column(String(255))  # User or agent who created the mapping
    is_auto_generated = Column(Boolean, default=False)  # True if created by AI agent
    confidence_score = Column(Integer, default=100)  # 0-100 confidence in the mapping
    created_at = Column(DateTime, default=datetime.utcnow)
    reviewed_at = Column(DateTime)
    reviewed_by = Column(String(255))
    
    # Relationships
    from_control = relationship("Control", foreign_keys=[from_control_id], back_populates="mappings_from")
    to_control = relationship("Control", foreign_keys=[to_control_id], back_populates="mappings_to")
    
    def __repr__(self):
        return f"<ControlMapping(id={self.id}, from={self.from_control_id}, to={self.to_control_id})>"
