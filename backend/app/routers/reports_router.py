"""
Technical assessment reports generation and exports.
"""
from fastapi import APIRouter, Depends, HTTPException, Query, Response
from fastapi.responses import HTMLResponse
from sqlalchemy.orm import Session
from typing import Optional, List
import json
import csv
import io
from app.database import get_db
from app.schemas.common import APIResponse
from app.schemas.reports import ReportOut
from app.crud.crud_reports import get_all_reports, get_report_by_id
from app.services.report_service import generate_live_technical_assessment

router = APIRouter(prefix="/reports", tags=["Reports"])

@router.post("/generate", response_model=APIResponse[ReportOut])
def generate_report(scenario_id: Optional[str] = None, db: Session = Depends(get_db)):
    try:
        report = generate_live_technical_assessment(db, scenario_id)
        return APIResponse(data=ReportOut.model_validate(report), message="Technical assessment report generated successfully.")
    except ValueError as ve:
        raise HTTPException(status_code=400, detail=str(ve))

@router.get("", response_model=APIResponse[List[ReportOut]])
def list_reports(scenario_id: Optional[str] = None, db: Session = Depends(get_db)):
    reports = get_all_reports(db, scenario_id)
    return APIResponse(data=[ReportOut.model_validate(r) for r in reports])

@router.get("/{report_id}", response_model=APIResponse[ReportOut])
def get_report(report_id: str, db: Session = Depends(get_db)):
    report = get_report_by_id(db, report_id)
    if not report:
        raise HTTPException(status_code=404, detail=f"Report '{report_id}' not found.")
    return APIResponse(data=ReportOut.model_validate(report))

@router.get("/{report_id}/export/csv")
def export_report_csv(report_id: str, db: Session = Depends(get_db)):
    report = get_report_by_id(db, report_id)
    if not report:
        raise HTTPException(status_code=404, detail="Report not found.")
    
    summary = report.summary_data
    key_metrics = summary.get("key_metrics_table", [])

    output = io.StringIO()
    writer = csv.writer(output)
    writer.writerow(["EV-BATSAFE PROTOTYPE ENGINEERING ASSESSMENT"])
    writer.writerow(["Report ID", report.report_id])
    writer.writerow(["Date Generated", report.created_at.isoformat()])
    writer.writerow(["Scenario", report.scenario_id])
    writer.writerow([])
    writer.writerow(["Metric", "Observed Value", "Unit", "Reference Envelope", "Provenance"])
    for m in key_metrics:
        writer.writerow([m.get("metric"), m.get("value"), m.get("unit"), m.get("reference"), m.get("provenance")])
    output.seek(0)
    return Response(
        content=output.getvalue(),
        media_type="text/csv",
        headers={"Content-Disposition": f"attachment; filename={report_id}_assessment.csv"}
    )

@router.get("/{report_id}/export/html", response_class=HTMLResponse)
def view_printable_report_html(report_id: str, db: Session = Depends(get_db)):
    report = get_report_by_id(db, report_id)
    if not report:
        raise HTTPException(status_code=404, detail="Report not found.")

    summary = report.summary_data
    metrics = summary.get("key_metrics_table", [])
    obs = report.observations_json or []
    recs = report.recommendations_json or []

    metrics_rows = "".join([
        f"<tr><td style='padding:8px;border:1px solid #cbd5e1;font-weight:600;'>{m['metric']}</td>"
        f"<td style='padding:8px;border:1px solid #cbd5e1;font-family:monospace;font-size:1.1em;'>{m['value']} {m['unit']}</td>"
        f"<td style='padding:8px;border:1px solid #cbd5e1;color:#475569;'>{m['reference']}</td>"
        f"<td style='padding:8px;border:1px solid #cbd5e1;'><span style='background:#f1f5f9;padding:2px 6px;border-radius:4px;font-size:0.8em;'>{m['provenance']}</span></td></tr>"
        for m in metrics
    ])

    obs_list = "".join([f"<li style='margin-bottom:6px;'>{o}</li>" for o in obs])
    recs_list = "".join([f"<li style='margin-bottom:6px;'>{r}</li>" for r in recs])

    html_content = f"""<!DOCTYPE html>
<html lang="en">
<head>
  <meta charset="UTF-8">
  <title>{report.title} - {report.report_id}</title>
  <style>
    body {{ font-family: -apple-system, BlinkMacSystemFont, "Segoe UI", Roboto, sans-serif; background: #fff; color: #0f172a; margin: 40px auto; max-width: 900px; line-height: 1.5; }}
    .header-badge {{ background: #eff6ff; color: #1d4ed8; border: 1px solid #bfdbfe; font-size: 0.85em; font-weight: 700; padding: 4px 12px; border-radius: 4px; display: inline-block; margin-bottom: 12px; }}
    h1 {{ color: #1e3a8a; margin-top: 4px; margin-bottom: 8px; font-size: 1.8em; }}
    .meta-bar {{ font-size: 0.9em; color: #64748b; border-bottom: 2px solid #e2e8f0; padding-bottom: 12px; margin-bottom: 24px; }}
    table {{ width: 100%; border-collapse: collapse; margin-top: 12px; margin-bottom: 24px; }}
    th {{ background: #f8fafc; border: 1px solid #cbd5e1; padding: 10px 8px; text-align: left; font-size: 0.85em; color: #475569; }}
    .card {{ background: #f8fafc; border: 1px solid #e2e8f0; padding: 16px; border-radius: 6px; margin-bottom: 20px; }}
    h2 {{ font-size: 1.25em; color: #1e293b; border-bottom: 1px solid #e2e8f0; padding-bottom: 6px; margin-top: 24px; }}
    .notice {{ background: #fffbeb; border-left: 4px solid #f59e0b; padding: 12px 16px; font-size: 0.85em; color: #92400e; margin-top: 30px; }}
    @media print {{ body {{ margin: 20px; }} .no-print {{ display: none; }} }}
  </style>
</head>
<body>
  <div class="no-print" style="margin-bottom: 20px;">
    <button onclick="window.print()" style="background: #2563eb; color: #fff; border: none; padding: 8px 16px; border-radius: 4px; cursor: pointer; font-weight: 600;">Print / Save as PDF</button>
  </div>
  <div class="header-badge">{report.header_notice}</div>
  <h1>{report.title}</h1>
  <div class="meta-bar">
    <strong>Report ID:</strong> {report.report_id} &nbsp;|&nbsp;
    <strong>Scenario:</strong> {report.scenario_id} &nbsp;|&nbsp;
    <strong>Config:</strong> {report.config_version} &nbsp;|&nbsp;
    <strong>Generated:</strong> {report.created_at.strftime('%Y-%m-%d %H:%M:%S UTC')}
  </div>

  <h2>1. Pack Configuration & Health Summary</h2>
  <table>
    <thead>
      <tr>
        <th>Metric Parameter</th>
        <th>Observed Value</th>
        <th>Configured Reference</th>
        <th>Provenance</th>
      </tr>
    </thead>
    <tbody>
      {metrics_rows}
    </tbody>
  </table>

  <h2>2. Engineering Observations</h2>
  <div class="card">
    <ul style="padding-left: 20px; margin: 0;">
      {obs_list}
    </ul>
  </div>

  <h2>3. Recommended Monitoring Considerations</h2>
  <div class="card">
    <ul style="padding-left: 20px; margin: 0;">
      {recs_list}
    </ul>
  </div>

  <h2>4. Engineering Methodology & Boundaries</h2>
  <div class="card" style="font-size: 0.9em; white-space: pre-line; color: #334155;">
{report.methodology_text}
  </div>

  <h2>5. Prototype Boundary Limitations</h2>
  <div class="card" style="font-size: 0.9em; white-space: pre-line; color: #334155;">
{report.limitations_text}
  </div>

  <div class="notice">
    <strong>Decision-Support Notice:</strong> This document is generated from simulated/prototype engineering telemetry. Thresholds represent Configured Engineering References. It does not certify battery condition or replace physical safety systems.
  </div>
</body>
</html>"""
    return HTMLResponse(content=html_content)
