from __future__ import annotations

from dataclasses import dataclass
from datetime import date, datetime, time, timedelta
from typing import Iterable, List, Optional, Sequence, Tuple

from django.db.models import QuerySet, Sum

from app.models import (
    Monitoring,
    MonitoringDetails,
    ScreenShotsMonitoring,
    PowerMonitoring,
)

ISO_DATE_FORMAT = "%Y-%m-%d"
ISO_TIMESTAMP_FORMAT = "%Y-%m-%d %H:%M:%S"


@dataclass(frozen=True)
class MonitoringFilter:
    org_id: int
    employee_ids: List[int]
    start_date: Optional[date]
    end_date: Optional[date]

    @classmethod
    def from_request(cls, request, org_id: int) -> "MonitoringFilter":
        params = request.GET if request.method == "GET" else request.POST
        employees = params.getlist("employee_id") or params.getlist("employees")
        employee_ids = _sanitize_employee_ids(employees)

        start_date = _parse_date(params.get("start_date"))
        end_date = _parse_date(params.get("end_date"))

        if start_date and end_date and start_date > end_date:
            start_date, end_date = end_date, start_date

        if not start_date and not end_date:
            start_date, end_date = _default_date_range()
        elif start_date and not end_date:
            end_date = start_date
        elif end_date and not start_date:
            start_date = end_date

        return cls(
            org_id=org_id,
            employee_ids=employee_ids,
            start_date=start_date,
            end_date=end_date,
        )

    def as_query_params(self) -> dict:
        params = {}
        if self.start_date:
            params["start_date"] = self.start_date.strftime(ISO_DATE_FORMAT)
        if self.end_date:
            params["end_date"] = self.end_date.strftime(ISO_DATE_FORMAT)
        for employee_id in self.employee_ids:
            params.setdefault("employee_id", []).append(str(employee_id))
        return params

    def formatted(self) -> Tuple[Optional[str], Optional[str]]:
        start_ts = _format_start_timestamp(self.start_date) if self.start_date else None
        end_ts = _format_end_timestamp(self.end_date) if self.end_date else None
        return start_ts, end_ts


def _default_date_range() -> Tuple[date, date]:
    today = date.today()
    return today - timedelta(days=6), today


def _sanitize_employee_ids(ids: Iterable) -> List[int]:
    cleaned: List[int] = []
    for value in ids:
        if value in (None, "", "None"):
            continue
        try:
            cleaned.append(int(value))
        except (TypeError, ValueError):
            continue
    return cleaned


def _parse_date(value: Optional[str]) -> Optional[date]:
    if not value:
        return None
    try:
        return datetime.strptime(value, ISO_DATE_FORMAT).date()
    except (ValueError, TypeError):
        return None


def _format_start_timestamp(value: Optional[date]) -> Optional[str]:
    if not value:
        return None
    start = datetime.combine(value, time.min)
    return start.strftime(ISO_TIMESTAMP_FORMAT)


def _format_end_timestamp(value: Optional[date]) -> Optional[str]:
    if not value:
        return None
    end = datetime.combine(value, time(hour=23, minute=59, second=59))
    return end.strftime(ISO_TIMESTAMP_FORMAT)


def filter_monitoring_logs(filters: MonitoringFilter) -> QuerySet:
    start_ts, end_ts = filters.formatted()
    qs = Monitoring.objects.filter(o_id_id=filters.org_id).exclude(m_title="")
    if filters.employee_ids:
        qs = qs.filter(e_id_id__in=filters.employee_ids)
    if start_ts:
        qs = qs.filter(m_log_ts__gte=start_ts)
    if end_ts:
        qs = qs.filter(m_log_ts__lte=end_ts)
    return qs.order_by("-m_log_ts")


def filter_monitoring_details(filters: MonitoringFilter) -> QuerySet:
    qs = MonitoringDetails.objects.filter(o_id_id=filters.org_id).exclude(md_title="")
    if filters.employee_ids:
        qs = qs.filter(e_id_id__in=filters.employee_ids)
    if filters.start_date:
        qs = qs.filter(md_date__gte=filters.start_date.strftime(ISO_DATE_FORMAT))
    if filters.end_date:
        qs = qs.filter(md_date__lte=filters.end_date.strftime(ISO_DATE_FORMAT))
    return qs.order_by("-md_date", "-id")


def filter_screenshots(filters: MonitoringFilter) -> QuerySet:
    start_ts, end_ts = filters.formatted()
    qs = ScreenShotsMonitoring.objects.filter(o_id_id=filters.org_id)
    if filters.employee_ids:
        qs = qs.filter(e_id_id__in=filters.employee_ids)
    if start_ts:
        qs = qs.filter(ssm_log_ts__gte=start_ts)
    if end_ts:
        qs = qs.filter(ssm_log_ts__lte=end_ts)
    return qs.order_by("-ssm_log_ts")


def filter_power_events(filters: MonitoringFilter) -> QuerySet:
    start_ts, end_ts = filters.formatted()
    qs = PowerMonitoring.objects.filter(o_id_id=filters.org_id)
    if filters.employee_ids:
        qs = qs.filter(e_id_id__in=filters.employee_ids)
    if start_ts:
        qs = qs.filter(pm_log_ts__gte=start_ts)
    if end_ts:
        qs = qs.filter(pm_log_ts__lte=end_ts)
    return qs.order_by("-pm_log_ts")


def summarize(filters: MonitoringFilter) -> dict:
    logs_qs = filter_monitoring_logs(filters)
    detail_qs = filter_monitoring_details(filters)
    screenshots_qs = filter_screenshots(filters)
    power_qs = filter_power_events(filters)

    total_time_seconds = 0
    for entry in detail_qs.values_list("md_total_time_seconds", flat=True):
        try:
            total_time_seconds += int(entry)
        except (TypeError, ValueError):
            continue

    return {
        "logs_count": logs_qs.count(),
        "detail_count": detail_qs.count(),
        "total_time_seconds": total_time_seconds,
        "screenshots_count": screenshots_qs.count(),
        "power_count": power_qs.count(),
    }


