from __future__ import annotations

import base64
import csv
import io
import zipfile
from datetime import datetime
from typing import Iterable, List, Sequence

from django.http import HttpResponse, StreamingHttpResponse
from reportlab.lib import colors
from reportlab.lib.pagesizes import A4
from reportlab.lib.units import cm
from reportlab.pdfgen import canvas


def stream_csv_response(filename: str, header: List[str], rows: Iterable[Iterable]):
    """
    Stream a CSV file back to the client.

    Parameters
    ----------
    filename: str
        Name of the file presented to the user.
    header: List[str]
        Sequence of CSV column headers.
    rows: Iterable[Iterable]
        Iterable that yields each row as a list/tuple.
    """

    def row_generator():
        buffer = io.StringIO()
        writer = csv.writer(buffer)
        writer.writerow(header)
        yield buffer.getvalue()
        buffer.seek(0)
        buffer.truncate(0)
        for row in rows:
            writer.writerow(row)
            yield buffer.getvalue()
            buffer.seek(0)
            buffer.truncate(0)

    response = StreamingHttpResponse(row_generator(), content_type="text/csv")
    response["Content-Disposition"] = f'attachment; filename="{filename}"'
    return response


def screenshot_zip_response(filename: str, screenshots: Sequence[dict], employee_lookup: dict) -> HttpResponse:
    """
    Build a ZIP archive containing screenshots.
    """
    buffer = io.BytesIO()
    with zipfile.ZipFile(buffer, "w", zipfile.ZIP_DEFLATED) as archive:
        for index, shot in enumerate(screenshots, start=1):
            raw_img = shot.get("ssm_img")
            if not raw_img:
                continue
            # Handle data URLs (data:image/png;base64,....)
            if "," in raw_img:
                raw_img = raw_img.split(",", 1)[1]
            try:
                image_bytes = base64.b64decode(raw_img)
            except (ValueError, TypeError):
                continue
            timestamp = shot.get("ssm_log_ts", "").replace(" ", "_").replace(":", "-")
            employee = employee_lookup.get(shot.get("e_id_id"), "employee")
            name = f"{index:03d}_{employee}_{timestamp or 'screenshot'}.png"
            archive.writestr(name, image_bytes)
    buffer.seek(0)
    response = HttpResponse(buffer, content_type="application/zip")
    response["Content-Disposition"] = f'attachment; filename="{filename}"'
    return response


def pdf_report_response(
    filename: str,
    filters,
    summary: dict,
    logs: Sequence[dict],
    details: Sequence[dict],
    power: Sequence[dict],
    employee_lookup: dict,
) -> HttpResponse:
    """
    Create a brief PDF report summarising monitoring activity.
    """
    buffer = io.BytesIO()
    pdf = canvas.Canvas(buffer, pagesize=A4)
    width, height = A4
    x_margin = 2 * cm
    y = height - 2 * cm

    def new_line(amount=0.6):
        nonlocal y
        y -= amount * cm
        if y < 2 * cm:
            pdf.showPage()
            pdf.setFont("Helvetica", 11)
            y = height - 2 * cm

    pdf.setFont("Helvetica-Bold", 16)
    pdf.drawString(x_margin, y, "Monitoring Summary")
    new_line()
    pdf.setFont("Helvetica", 11)

    date_range = ""
    if filters.start_date and filters.end_date:
        date_range = f"{filters.start_date.strftime('%Y-%m-%d')} to {filters.end_date.strftime('%Y-%m-%d')}"
    elif filters.start_date:
        date_range = filters.start_date.strftime('%Y-%m-%d')
    elif filters.end_date:
        date_range = filters.end_date.strftime('%Y-%m-%d')

    pdf.drawString(x_margin, y, f"Generated: {datetime.utcnow().strftime('%Y-%m-%d %H:%M:%S')} UTC")
    new_line()
    pdf.drawString(x_margin, y, f"Date range: {date_range or 'All available data'}")
    new_line()
    pdf.drawString(x_margin, y, f"Employees filtered: {', '.join(str(e) for e in filters.employee_ids) or 'All'}")
    new_line(1.0)

    pdf.setFont("Helvetica-Bold", 12)
    pdf.drawString(x_margin, y, "Snapshot")
    new_line()
    pdf.setFont("Helvetica", 11)
    pdf.drawString(x_margin, y, f"App switches: {summary.get('logs_count', 0)}")
    new_line()
    pdf.drawString(x_margin, y, f"Tracked entries: {summary.get('detail_count', 0)} "
                               f"({summary.get('total_time_seconds', 0)} seconds)")
    new_line()
    pdf.drawString(x_margin, y, f"Screenshots: {summary.get('screenshots_count', 0)}")
    new_line()
    pdf.drawString(x_margin, y, f"Power events: {summary.get('power_count', 0)}")
    new_line(1.0)

    def draw_table(title: str, rows: Sequence[Sequence[str]], headers: Sequence[str], max_rows: int = 10):
        nonlocal y
        if not rows:
            return
        pdf.setFont("Helvetica-Bold", 12)
        pdf.drawString(x_margin, y, title)
        new_line()
        pdf.setFont("Helvetica", 10)
        pdf.setFillColor(colors.grey)
        pdf.rect(x_margin, y - 0.3 * cm, width - 4 * cm, 0.35 * cm, fill=1, stroke=0)
        pdf.setFillColor(colors.white)
        pdf.drawString(x_margin + 0.1 * cm, y - 0.1 * cm, " | ".join(headers))
        pdf.setFillColor(colors.black)
        new_line(0.6)
        pdf.setFont("Helvetica", 9)
        for idx, row in enumerate(rows[:max_rows], start=1):
            pdf.drawString(x_margin, y, " | ".join(str(item)[:80] for item in row))
            new_line(0.55)

    logs_rows = [
        (entry.get("m_log_ts"), employee_lookup.get(entry.get("e_id_id"), "Unknown"), entry.get("m_title"))
        for entry in logs
    ]
    draw_table("Recent app usage", logs_rows, ["Timestamp", "Employee", "Application"])

    detail_rows = [
        (entry.get("md_date"), employee_lookup.get(entry.get("e_id_id"), "Unknown"), entry.get("md_title"),
         entry.get("md_total_time_seconds"))
        for entry in details
    ]
    draw_table("Detailed activity (seconds)", detail_rows, ["Date", "Employee", "Application", "Seconds"])

    power_rows = [
        (entry.get("pm_log_ts"), employee_lookup.get(entry.get("e_id_id"), "Unknown"), entry.get("pm_status"))
        for entry in power
    ]
    draw_table("Recent power events", power_rows, ["Timestamp", "Employee", "Status"])

    pdf.showPage()
    pdf.save()
    buffer.seek(0)
    response = HttpResponse(buffer, content_type="application/pdf")
    response["Content-Disposition"] = f'attachment; filename="{filename}"'
    return response

