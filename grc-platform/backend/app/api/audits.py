"""
Audit API endpoints.

Manages internal and external audits with gap analysis.
"""
from fastapi import APIRouter, Depends, HTTPException, status
from sqlalchemy.orm import Session
from typing import List, Optional
from datetime import date

from ..core.database import get_db
from ..models.audit import Audit, AuditScope, AuditType, AuditStatus
from ..models.finding import Finding

router = APIRouter()


@router.get("/", response_model=List[dict])
async def list_audits(
    skip: int = 0,
    limit: int = 100,
    audit_type: Optional[str] = None,
    status_filter: Optional[str] = None,
    db: Session = Depends(get_db)
):
    """List all audits with optional filters."""
    query = db.query(Audit)
    
    if audit_type:
        query = query.filter(Audit.audit_type == audit_type)
    if status_filter:
        query = query.filter(Audit.status == status_filter)
    
    audits = query.order_by(Audit.planned_start.desc()).offset(skip).limit(limit).all()
    
    return [
        {
            "id": a.id,
            "audit_name": a.audit_name,
            "audit_type": a.audit_type.value,
            "status": a.status.value,
            "period_start": a.period_start,
            "period_end": a.period_end,
            "planned_start": a.planned_start,
            "planned_end": a.planned_end,
            "findings_count": a.findings_count,
            "overall_result": a.overall_result
        }
        for a in audits
    ]


@router.post("/", response_model=dict, status_code=status.HTTP_201_CREATED)
async def create_audit(audit_data: dict, db: Session = Depends(get_db)):
    """Create a new audit."""
    # Validate required fields
    required_fields = ["audit_name", "audit_type", "period_start", "period_end"]
    for field in required_fields:
        if field not in audit_data:
            raise HTTPException(status_code=400, detail=f"Missing required field: {field}")
    
    audit = Audit(
        audit_name=audit_data["audit_name"],
        audit_type=AuditType(audit_data.get("audit_type", "internal")),
        scope_description=audit_data.get("scope_description"),
        auditor_name=audit_data.get("auditor_name"),
        auditor_organization=audit_data.get("auditor_organization"),
        period_start=date.fromisoformat(audit_data["period_start"]),
        period_end=date.fromisoformat(audit_data["period_end"]),
        planned_start=date.fromisoformat(audit_data.get("planned_start", audit_data["period_start"])),
        planned_end=date.fromisoformat(audit_data.get("planned_end", audit_data["period_end"])),
    )
    
    db.add(audit)
    db.commit()
    db.refresh(audit)
    
    return {
        "id": audit.id,
        "audit_name": audit.audit_name,
        "status": audit.status.value,
        "message": "Audit created successfully"
    }


@router.get("/{audit_id}", response_model=dict)
async def get_audit(audit_id: int, db: Session = Depends(get_db)):
    """Get detailed information about an audit."""
    audit = db.query(Audit).filter(Audit.id == audit_id).first()
    
    if not audit:
        raise HTTPException(status_code=404, detail="Audit not found")
    
    return {
        "id": audit.id,
        "audit_name": audit.audit_name,
        "audit_type": audit.audit_type.value,
        "status": audit.status.value,
        "scope_description": audit.scope_description,
        "auditor_name": audit.auditor_name,
        "auditor_organization": audit.auditor_organization,
        "period_start": audit.period_start,
        "period_end": audit.period_end,
        "planned_start": audit.planned_start,
        "planned_end": audit.planned_end,
        "actual_start": audit.actual_start,
        "actual_end": audit.actual_end,
        "findings_count": audit.findings_count,
        "critical_findings": audit.critical_findings,
        "high_findings": audit.high_findings,
        "medium_findings": audit.medium_findings,
        "low_findings": audit.low_findings,
        "overall_result": audit.overall_result,
        "scopes": [
            {
                "id": s.id,
                "scope_name": s.scope_name,
                "organizational_unit": s.organizational_unit,
                "is_active": s.is_active
            }
            for s in audit.scopes
        ],
        "findings_summary": [
            {
                "id": f.id,
                "finding_id": f.finding_id,
                "title": f.title,
                "severity": f.severity.value,
                "status": f.status.value
            }
            for f in audit.findings[:10]  # Limit to first 10
        ]
    }


@router.post("/{audit_id}/run-gap-analysis", response_model=dict)
async def run_gap_analysis(audit_id: int, db: Session = Depends(get_db)):
    """
    Execute gap analysis for an audit.
    
    Compares expected control evidence vs observed evidence and generates findings.
    This would be handled by the Gap Analyzer Agent.
    """
    audit = db.query(Audit).filter(Audit.id == audit_id).first()
    
    if not audit:
        raise HTTPException(status_code=404, detail="Audit not found")
    
    # Placeholder for agent-based gap analysis
    # In production, this would trigger the Gap Analyzer Agent
    
    return {
        "status": "initiated",
        "audit_id": audit_id,
        "message": "Gap analysis started",
        "estimated_completion": "5-10 minutes",
        "job_id": f"gap-analysis-{audit_id}-20240101"
    }


@router.get("/{audit_id}/findings", response_model=List[dict])
async def get_audit_findings(
    audit_id: int,
    severity: Optional[str] = None,
    db: Session = Depends(get_db)
):
    """Get all findings for an audit."""
    audit = db.query(Audit).filter(Audit.id == audit_id).first()
    
    if not audit:
        raise HTTPException(status_code=404, detail="Audit not found")
    
    query = db.query(Finding).filter(Finding.audit_id == audit_id)
    
    if severity:
        query = query.filter(Finding.severity == severity)
    
    findings = query.all()
    
    return [
        {
            "id": f.id,
            "finding_id": f.finding_id,
            "title": f.title,
            "severity": f.severity.value,
            "status": f.status.value,
            "due_date": f.due_date,
            "owner": f.owner.full_name if f.owner else None
        }
        for f in findings
    ]
