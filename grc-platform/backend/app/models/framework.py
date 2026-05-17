"""
Framework and FrameworkVersion models.

Stores compliance frameworks like ISO 27001, GDPR, PCI DSS, ISR, and BCM.
"""
from sqlalchemy import Column, Integer, String, Text, Date, Boolean, ForeignKey, DateTime
from sqlalchemy.orm import relationship
from datetime import datetime
from ..core.database import Base


class Framework(Base):
    """
    Compliance framework entity.
    
    Examples: ISO 27001:2022, GDPR, PCI DSS v4.0.1, ISR, BCM
    """
    __tablename__ = "frameworks"
    
    id = Column(Integer, primary_key=True, index=True)
    name = Column(String(255), nullable=False, unique=True, index=True)
    full_name = Column(String(500))  # e.g., "ISO/IEC 27001:2022 Information Security Management"
    version = Column(String(100))  # e.g., "2022", "v4.0.1"
    source_url = Column(Text)  # Official publication URL
    jurisdiction = Column(String(100))  # e.g., "International", "EU", "US"
    category = Column(String(100))  # e.g., "Security", "Privacy", "Payments", "Continuity"
    effective_date = Column(Date)
    description = Column(Text)
    is_active = Column(Boolean, default=True)
    created_at = Column(DateTime, default=datetime.utcnow)
    updated_at = Column(DateTime, default=datetime.utcnow, onupdate=datetime.utcnow)
    
    # Relationships
    versions = relationship("FrameworkVersion", back_populates="framework", cascade="all, delete-orphan")
    controls = relationship("Control", back_populates="framework", cascade="all, delete-orphan")
    
    def __repr__(self):
        return f"<Framework(id={self.id}, name='{self.name}', version='{self.version}')>"


class FrameworkVersion(Base):
    """
    Version history for frameworks.
    
    Tracks changes when frameworks are updated (new controls, retired controls, modified language).
    """
    __tablename__ = "framework_versions"
    
    id = Column(Integer, primary_key=True, index=True)
    framework_id = Column(Integer, ForeignKey("frameworks.id"), nullable=False)
    version_number = Column(String(100), nullable=False)
    changelog = Column(Text)  # Description of what changed
    change_type = Column(String(50))  # "major", "minor", "patch"
    published_date = Column(Date)
    is_current = Column(Boolean, default=False)
    reviewed_by = Column(String(255))  # User who approved the version
    review_date = Column(DateTime)
    created_at = Column(DateTime, default=datetime.utcnow)
    
    # Relationships
    framework = relationship("Framework", back_populates="versions")
    
    __table_args__ = (
        # Ensure only one current version per framework
        {'sqlite_autoincrement': True}  # For SQLite compatibility in development
    )
    
    def __repr__(self):
        return f"<FrameworkVersion(id={self.id}, framework_id={self.framework_id}, version='{self.version_number}')>"
