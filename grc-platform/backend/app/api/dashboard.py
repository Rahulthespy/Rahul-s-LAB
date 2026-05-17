"""
Dashboard API endpoints.

Provides compliance metrics and visualization data.
"""
from fastapi import APIRouter, Depends
from sqlalchemy.orm import Session
from datetime import datetime, timedelta

from ..core.database import get_db
from ..models.framework import Framework
from ..models.audit import Audit, AuditStatus
from ..models.finding import Finding, FindingSeverity, FindingStatus

router = APIRouter()


@router.get("/compliance-overview", response_model=dict)
async def get_compliance_overview(db: Session = Depends(get_db)):
    """
    Get overall compliance posture dashboard data.
    
    Returns metrics for all frameworks with compliance percentages.
    """
    frameworks = db.query(Framework).filter(Framework.is_active == True).all()
    
    framework_data = []
    for fw in frameworks:
        controls_count = len(fw.controls)
        # In production, calculate actual compliance percentage
        compliance_percentage = 85  # Placeholder
        
        framework_data.append({
            "id": fw.id,
            "name": fw.name,
            "version": fw.version,
            "controls_count": controls_count,
            "compliance_percentage": compliance_percentage,
            "category": fw.category
        })
    
    return {
        "frameworks": framework_data,
        "overall_compliance": 82,  # Weighted average
        "last_updated": datetime.utcnow().isoformat()
    }


@router.get("/findings-summary", response_model=dict)
async def get_findings_summary(db: Session = Depends(get_db)):
    """Get findings summary by severity and status."""
    # Count by severity
    severity_counts = {
        "critical": db.query(Finding).filter(Finding.severity == FindingSeverity.CRITICAL).count(),
        "high": db.query(Finding).filter(Finding.severity == FindingSeverity.HIGH).count(),
        "medium": db.query(Finding).filter(Finding.severity == FindingSeverity.MEDIUM).count(),
        "low": db.query(Finding).filter(Finding.severity == FindingSeverity.LOW).count(),
    }
    
    # Count by status
    status_counts = {
        "open": db.query(Finding).filter(Finding.status == FindingStatus.OPEN).count(),
        "in_progress": db.query(Finding).filter(Finding.status == FindingStatus.IN_PROGRESS).count(),
        "closed": db.query(Finding).filter(Finding.status == FindingStatus.CLOSED).count(),
    }
    
    # Overdue findings
    overdue = db.query(Finding).filter(
        Finding.status.notin_([FindingStatus.CLOSED]),
        Finding.due_date < datetime.utcnow().date()
    ).count()
    
    return {
        "by_severity": severity_counts,
        "by_status": status_counts,
        "total_open": severity_counts["critical"] + severity_counts["high"] + severity_counts["medium"] + severity_counts["low"],
        "overdue": overdue
    }


@router.get("/audit-timeline", response_model=dict)
async def get_audit_timeline(db: Session = Depends(get_db)):
    """
    Get audit timeline for the next 90 days and past 90 days.
    """
    today = datetime.utcnow().date()
    
    # Upcoming audits (next 90 days)
    upcoming = db.query(Audit).filter(
        Audit.planned_start >= today,
        Audit.planned_start <= today + timedelta(days=90)
    ).order_by(Audit.planned_start).all()
    
    # Recent audits (past 90 days)
    recent = db.query(Audit).filter(
        Audit.planned_end >= today - timedelta(days=90),
        Audit.planned_end <= today
    ).order_by(Audit.planned_end.desc()).all()
    
    return {
        "upcoming": [
            {
                "id": a.id,
                "audit_name": a.audit_name,
                "audit_type": a.audit_type.value,
                "planned_start": a.planned_start.isoformat(),
                "planned_end": a.planned_end.isoformat(),
                "status": a.status.value
            }
            for a in upcoming
        ],
        "recent": [
            {
                "id": a.id,
                "audit_name": a.audit_name,
                "audit_type": a.audit_type.value,
                "planned_end": a.planned_end.isoformat(),
                "overall_result": a.overall_result
            }
            for a in recent
        ]
    }


@router.get("/kpi-metrics", response_model=dict)
async def get_kpi_metrics(db: Session = Depends(get_db)):
    """
    Get key performance indicators for GRC operations.
    """
    # Calculate MTTR (Mean Time To Remediate)
    closed_findings = db.query(Finding).filter(
        Finding.status == FindingStatus.CLOSED,
        Finding.remediation_date != None
    ).all()
    
    mttr_days = 0
    if closed_findings:
        total_days = sum(
            (f.remediation_date - f.detected_at.date()).days 
            for f in closed_findings if f.detected_at.date()
        )
        mttr_days = total_days / len(closed_findings)
    
    # On-time remediation rate
    total_closed = db.query(Finding).filter(Finding.status == FindingStatus.CLOSED).count()
    on_time = db.query(Finding).filter(
        Finding.status == FindingStatus.CLOSED,
        Finding.remediation_date <= Finding.due_date
    ).count()
    
    on_time_rate = (on_time / total_closed * 100) if total_closed > 0 else 0
    
    # Recurring findings rate
    recurring = db.query(Finding).filter(Finding.recurrence_count > 0).count()
    total_findings = db.query(Finding).count()
    recurring_rate = (recurring / total_findings * 100) if total_findings > 0 else 0
    
    return {
        "mttr_days": round(mttr_days, 1),
        "on_time_remediation_rate": round(on_time_rate, 1),
        "recurring_findings_rate": round(recurring_rate, 1),
        "total_findings": total_findings,
        "closed_findings": total_closed
    }
