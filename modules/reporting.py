from pathlib import Path

import pandas as pd
from reportlab.lib import colors
from reportlab.lib.pagesizes import A4
from reportlab.lib.styles import getSampleStyleSheet
from reportlab.platypus import Paragraph, SimpleDocTemplate, Spacer, Table, TableStyle

from database.models import Analysis


def export_csv(session, output_path: str) -> str:
    rows = [{
        "id": item.id,
        "filename": item.filename,
        "created_at": item.created_at.isoformat(),
        "total_vehicles": item.total_vehicles,
        "cars": item.car_count,
        "buses": item.bus_count,
        "trucks": item.truck_count,
        "motorcycles": item.motorcycle_count,
        "density": item.density,
        "peak_vehicles": item.peak_vehicles,
        "status": item.status,
    } for item in session.query(Analysis).order_by(Analysis.created_at.desc()).all()]
    pd.DataFrame(rows).to_csv(output_path, index=False)
    return output_path


def export_pdf(session, output_path: str) -> str:
    analyses = session.query(Analysis).order_by(Analysis.created_at.desc()).all()
    document = SimpleDocTemplate(output_path, pagesize=A4)
    styles = getSampleStyleSheet()
    story = [
        Paragraph("Smart Traffic Intelligence - Analysis Report", styles["Title"]),
        Spacer(1, 12),
        Paragraph(
            "This report summarizes stored media-analysis records. "
            "Potential incidents require human verification and are not confirmed accidents.",
            styles["BodyText"],
        ),
        Spacer(1, 16),
    ]
    if not analyses:
        story.append(Paragraph("No traffic analyses are currently stored.", styles["BodyText"]))
    else:
        data = [["File", "Vehicles", "Density", "Peak", "Incidents"]]
        for item in analyses:
            incident_count = len(item.incidents)
            data.append([item.filename[:32], str(item.total_vehicles), item.density, str(item.peak_vehicles), str(incident_count)])
        table = Table(data, repeatRows=1)
        table.setStyle(TableStyle([
            ("BACKGROUND", (0, 0), (-1, 0), colors.HexColor("#1D4ED8")),
            ("TEXTCOLOR", (0, 0), (-1, 0), colors.white),
            ("GRID", (0, 0), (-1, -1), 0.5, colors.grey),
            ("FONTNAME", (0, 0), (-1, 0), "Helvetica-Bold"),
            ("ROWBACKGROUNDS", (0, 1), (-1, -1), [colors.white, colors.HexColor("#EAF2FF")]),
        ]))
        story.append(table)
    document.build(story)
    return str(output_path)
