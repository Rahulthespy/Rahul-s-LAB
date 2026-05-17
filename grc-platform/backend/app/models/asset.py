"""
Asset and Evidence models.

Represents IT assets, systems, and compliance evidence.
"""
from sqlalchemy import Column, Integer, String, Text, DateTime, ForeignKey, Boolean, Enum as SQLEnum, Float
from sqlalchemy.orm import relationship
from datetime import datetime
import enum
from ..core.database import Base


class AssetType(str, enum.Enum):
    """Types of assets."""
    SERVER = "server"
    WORKSTATION = "workstation"
    NETWORK_DEVICE = "network_device"
    DATABASE = "database"
    APPLICATION = "application"
    CLOUD_SERVICE = "cloud_service"
    IOT_DEVICE = "iot_device"
    INDUSTRIAL_CONTROL = "industrial_control"  # ICS/SCADA
    DOCUMENT = "document"
    PROCESS = "process"
    PERSON = "person"


class AssetCriticality(str, enum.Enum):
    """Criticality levels for assets."""
    CRITICAL = "critical"
    HIGH = "high"
    MEDIUM = "medium"
    LOW = "low"


class DataClassification(str, enum.Enum):
    """Data classification levels."""
    PUBLIC = "public"
    INTERNAL = "internal"
    CONFIDENTIAL = "confidential"
    RESTRICTED = "restricted"
    PII = "pii"
    PCI = "pci"  # Payment card data


class Asset(Base):
    """
    IT asset or business asset in scope for compliance.
    
    Links to findings, evidence, and control implementations.
    """
    __tablename__ = "assets"
    
    id = Column(Integer, primary_key=True, index=True)
    asset_name = Column(String(255), nullable=False)
    asset_type = Column(SQLEnum(AssetType), nullable=False)
    description = Column(Text)
    
    # Classification
    criticality = Column(SQLEnum(AssetCriticality), default=AssetCriticality.MEDIUM)
    data_classification = Column(SQLEnum(DataClassification))
    
    # Ownership
    owner_id = Column(Integer, ForeignKey("users.id"), index=True)
    department = Column(String(255))
    location = Column(String(255))
    
    # Technical details
    ip_address = Column(String(45))  # IPv4 or IPv6
    hostname = Column(String(255))
    os_type = Column(String(100))
    os_version = Column(String(100))
    vendor = Column(String(255))
    model = Column(String(255))
    serial_number = Column(String(100))
    
    # Environment
    environment = Column(String(100))  # production, staging, development, test
    cloud_provider = Column(String(100))  # AWS, Azure, GCP, etc.
    cloud_region = Column(String(100))
    is_internet_facing = Column(Boolean, default=False)
    
    # Compliance relevance
    in_scope_for = Column(Text)  # JSON array of framework IDs
    last_assessed = Column(DateTime)
    assessment_status = Column(String(100))  # compliant, non_compliant, not_assessed
    
    # Lifecycle
    purchase_date = Column(Date)
    end_of_life_date = Column(Date)
    decommission_date = Column(Date)
    
    # Status
    is_active = Column(Boolean, default=True)
    
    # Timestamps
    created_at = Column(DateTime, default=datetime.utcnow)
    updated_at = Column(DateTime, default=datetime.utcnow, onupdate=datetime.utcnow)
    
    # Relationships
    owner = relationship("User", foreign_keys=[owner_id])
    findings = relationship("Finding", back_populates="asset", cascade="all, delete-orphan")
    evidence_items = relationship("Evidence", back_populates="asset", cascade="all, delete-orphan")
    
    def __repr__(self):
        return f"<Asset(id={self.id}, name='{self.asset_name}', type='{self.asset_type.value}')>"


class EvidenceType(str, enum.Enum):
    """Types of compliance evidence."""
    DOCUMENT = "document"
    SCREENSHOT = "screenshot"
    LOG_FILE = "log_file"
    CONFIGURATION_FILE = "configuration_file"
    POLICY = "policy"
    PROCEDURE = "procedure"
    RECORD = "record"
    AUTOMATED_TEST = "automated_test"
    INTERVIEW = "interview"
    OBSERVATION = "observation"


class Evidence(Base):
    """
    Evidence supporting control implementation or compliance.
    
    Can be documents, screenshots, logs, configurations, or automated test results.
    """
    __tablename__ = "evidence"
    
    id = Column(Integer, primary_key=True, index=True)
    evidence_name = Column(String(500), nullable=False)
    evidence_type = Column(SQLEnum(EvidenceType), nullable=False)
    description = Column(Text)
    
    # Linkage
    asset_id = Column(Integer, ForeignKey("assets.id"), index=True)
    control_id = Column(Integer, ForeignKey("controls.id"), index=True)
    uploaded_by = Column(Integer, ForeignKey("users.id"))
    
    # Storage
    storage_path = Column(Text)  # Path in object storage
    file_hash = Column(String(64))  # SHA-256 for integrity verification
    file_size = Column(Integer)  # In bytes
    mime_type = Column(String(100))
    
    # Metadata
    source_system = Column(String(255))  # Where evidence came from
    collection_method = Column(String(255))  # manual, automated_scan, api_import
    is_auto_collected = Column(Boolean, default=False)
    
    # Validity
    valid_from = Column(DateTime)
    valid_until = Column(DateTime)  # When evidence expires
    is_current = Column(Boolean, default=True)
    
    # Review
    reviewed_by = Column(Integer, ForeignKey("users.id"))
    reviewed_at = Column(DateTime)
    review_notes = Column(Text)
    
    # Timestamps
    created_at = Column(DateTime, default=datetime.utcnow)
    updated_at = Column(DateTime, default=datetime.utcnow, onupdate=datetime.utcnow)
    
    # Relationships
    asset = relationship("Asset", back_populates="evidence_items")
    control = relationship("Control")
    uploader = relationship("User", foreign_keys=[uploaded_by])
    reviewer = relationship("User", foreign_keys=[reviewed_by])
    
    def __repr__(self):
        return f"<Evidence(id={self.id}, name='{self.evidence_name}', type='{self.evidence_type.value}')>"
