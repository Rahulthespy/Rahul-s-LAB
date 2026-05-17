"""
Framework API endpoints.

Manages compliance frameworks (ISO 27001, GDPR, PCI DSS, ISR, BCM).
"""
from fastapi import APIRouter, Depends, HTTPException, status
from sqlalchemy.orm import Session
from typing import List, Optional

from ..core.database import get_db
from ..models.framework import Framework, FrameworkVersion
from ..models.control import Control

router = APIRouter()


@router.get("/", response_model=List[dict])
async def list_frameworks(
    skip: int = 0,
    limit: int = 100,
    category: Optional[str] = None,
    is_active: bool = True,
    db: Session = Depends(get_db)
):
    """
    List all compliance frameworks.
    
    - **category**: Filter by category (Security, Privacy, Payments, Continuity)
    - **is_active**: Only return active frameworks
    """
    query = db.query(Framework)
    
    if category:
        query = query.filter(Framework.category == category)
    if is_active:
        query = query.filter(Framework.is_active == True)
    
    frameworks = query.offset(skip).limit(limit).all()
    
    return [
        {
            "id": fw.id,
            "name": fw.name,
            "full_name": fw.full_name,
            "version": fw.version,
            "category": fw.category,
            "jurisdiction": fw.jurisdiction,
            "is_active": fw.is_active,
            "controls_count": len(fw.controls)
        }
        for fw in frameworks
    ]


@router.get("/{framework_id}", response_model=dict)
async def get_framework(framework_id: int, db: Session = Depends(get_db)):
    """Get detailed information about a specific framework."""
    framework = db.query(Framework).filter(Framework.id == framework_id).first()
    
    if not framework:
        raise HTTPException(status_code=404, detail="Framework not found")
    
    return {
        "id": framework.id,
        "name": framework.name,
        "full_name": framework.full_name,
        "version": framework.version,
        "source_url": framework.source_url,
        "jurisdiction": framework.jurisdiction,
        "category": framework.category,
        "effective_date": framework.effective_date,
        "description": framework.description,
        "is_active": framework.is_active,
        "controls": [
            {
                "id": c.id,
                "control_id": c.control_id,
                "title": c.title,
                "category": c.category.value if c.category else None
            }
            for c in framework.controls
        ],
        "versions": [
            {
                "id": v.id,
                "version_number": v.version_number,
                "change_type": v.change_type,
                "published_date": v.published_date,
                "is_current": v.is_current
            }
            for v in framework.versions
        ]
    }


@router.post("/sync", response_model=dict)
async def sync_framework_updates(db: Session = Depends(get_db)):
    """
    Trigger framework update synchronization.
    
    Checks for updates from official sources and creates new versions if changes detected.
    This would typically be handled by the Framework Registry Agent.
    """
    # Placeholder for agent-based sync logic
    return {
        "status": "initiated",
        "message": "Framework synchronization started",
        "frameworks_checked": 5,
        "updates_found": 0
    }


@router.get("/{framework_id}/versions", response_model=List[dict])
async def get_framework_versions(framework_id: int, db: Session = Depends(get_db)):
    """Get version history for a framework."""
    framework = db.query(Framework).filter(Framework.id == framework_id).first()
    
    if not framework:
        raise HTTPException(status_code=404, detail="Framework not found")
    
    return [
        {
            "id": v.id,
            "version_number": v.version_number,
            "changelog": v.changelog,
            "change_type": v.change_type,
            "published_date": v.published_date,
            "is_current": v.is_current,
            "reviewed_by": v.reviewed_by,
            "review_date": v.review_date
        }
        for v in sorted(framework.versions, key=lambda x: x.created_at, reverse=True)
    ]


@router.get("/{framework_id}/controls", response_model=List[dict])
async def get_framework_controls(
    framework_id: int,
    category: Optional[str] = None,
    db: Session = Depends(get_db)
):
    """Get all controls for a framework."""
    framework = db.query(Framework).filter(Framework.id == framework_id).first()
    
    if not framework:
        raise HTTPException(status_code=404, detail="Framework not found")
    
    query = db.query(Control).filter(Control.framework_id == framework_id)
    
    if category:
        query = query.filter(Control.category == category)
    
    controls = query.all()
    
    return [
        {
            "id": c.id,
            "control_id": c.control_id,
            "title": c.title,
            "description": c.description,
            "intent": c.intent,
            "category": c.category.value if c.category else None,
            "testing_method": c.testing_method,
            "is_active": c.is_active
        }
        for c in controls
    ]
