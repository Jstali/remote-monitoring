from __future__ import annotations

from typing import Iterable, List, Tuple

from django.conf import settings
from rest_framework import serializers, status
from rest_framework.authentication import SessionAuthentication, TokenAuthentication
from rest_framework.permissions import IsAuthenticated
from rest_framework.response import Response
from rest_framework.views import APIView

from app.models import Employee
from app.services.monitoring import (
    MonitoringFilter,
    ISO_DATE_FORMAT,
    filter_monitoring_details,
    filter_monitoring_logs,
    filter_power_events,
    filter_screenshots,
    summarize as summarize_monitoring,
)
from app.views import _format_seconds_hhmmss
from app.utils.export_helpers import stream_csv_response


MAX_API_LIMIT = 1000


def _resolve_org_id(request) -> Tuple[int, Response]:
    if "o_id" in request.session:
        return request.session["o_id"], None
    org_param = request.query_params.get("org_id")
    if not org_param:
        return None, Response({"detail": "org_id is required for token requests."}, status=status.HTTP_400_BAD_REQUEST)
    try:
        return int(org_param), None
    except (TypeError, ValueError):
        return None, Response({"detail": "org_id must be an integer."}, status=status.HTTP_400_BAD_REQUEST)


def _resolve_limit_offset(request) -> Tuple[int, int]:
    default_limit = getattr(settings, "REST_FRAMEWORK", {}).get("PAGE_SIZE", 100)
    try:
        limit = int(request.query_params.get("limit", default_limit))
    except (TypeError, ValueError):
        limit = default_limit
    try:
        offset = int(request.query_params.get("offset", 0))
    except (TypeError, ValueError):
        offset = 0
    limit = max(1, min(limit, MAX_API_LIMIT))
    offset = max(0, offset)
    return limit, offset


def _employee_lookup(org_id: int) -> dict:
    return {
        emp.id: emp.e_name
        for emp in Employee.objects.filter(o_id_id=org_id).only("id", "e_name")
    }



class MonitoringLogSerializer(serializers.Serializer):
    id = serializers.IntegerField()
    timestamp = serializers.CharField()
    employee_id = serializers.IntegerField()
    employee_name = serializers.CharField()
    application = serializers.CharField()


class MonitoringDetailSerializer(serializers.Serializer):
    id = serializers.IntegerField()
    date = serializers.CharField()
    employee_id = serializers.IntegerField()
    employee_name = serializers.CharField()
    application = serializers.CharField()
    total_seconds = serializers.IntegerField()
    formatted_duration = serializers.CharField()


class MonitoringScreenshotSerializer(serializers.Serializer):
    id = serializers.IntegerField()
    timestamp = serializers.CharField()
    employee_id = serializers.IntegerField()
    employee_name = serializers.CharField()
    image = serializers.CharField(required=False, allow_null=True)


class MonitoringPowerSerializer(serializers.Serializer):
    id = serializers.IntegerField()
    timestamp = serializers.CharField()
    employee_id = serializers.IntegerField()
    employee_name = serializers.CharField()
    status = serializers.CharField()


class MonitoringSummarySerializer(serializers.Serializer):
    logs_count = serializers.IntegerField()
    detail_count = serializers.IntegerField()
    total_time_seconds = serializers.IntegerField()
    total_time_display = serializers.CharField()
    screenshots_count = serializers.IntegerField()
    power_count = serializers.IntegerField()


class MonitoringBaseAPIView(APIView):
    authentication_classes = [SessionAuthentication, TokenAuthentication]
    permission_classes = [IsAuthenticated]
    csv_filename = "export.csv"

    def get_filters(self, request, org_id: int) -> MonitoringFilter:
        # request here is DRF Request; MonitoringFilter expects Django HttpRequest
        django_request = request._request  # noqa: SLF001
        return MonitoringFilter.from_request(django_request, org_id=org_id)

    def is_csv(self, request) -> bool:
        return request.query_params.get("format", "").lower() == "csv"


class MonitoringLogsApiView(MonitoringBaseAPIView):
    csv_filename = "monitoring_logs.csv"

    def get(self, request):
        org_id, error_response = _resolve_org_id(request)
        if error_response:
            return error_response
        filters = self.get_filters(request, org_id=org_id)
        employee_mapping = _employee_lookup(org_id)
        queryset = filter_monitoring_logs(filters)

        if self.is_csv(request):
            rows = (
                [item["m_log_ts"], item["e_id_id"], employee_mapping.get(item["e_id_id"], "Unknown"), item["m_title"]]
                for item in queryset.values("m_log_ts", "e_id_id", "m_title")
            )
            header = ["timestamp", "employee_id", "employee_name", "application"]
            return stream_csv_response(self.csv_filename, header, rows)

        limit, offset = _resolve_limit_offset(request)
        total = queryset.count()
        data_slice = list(
            queryset.values("id", "m_log_ts", "m_title", "e_id_id")[offset : offset + limit]
        )
        for row in data_slice:
            row["timestamp"] = row.pop("m_log_ts")
            row["employee_id"] = row.pop("e_id_id")
            row["employee_name"] = employee_mapping.get(row["employee_id"], "Unknown")
            row["application"] = row.pop("m_title")

        serializer = MonitoringLogSerializer(data_slice, many=True)
        serializer.is_valid(raise_exception=False)
        next_offset = offset + limit if offset + limit < total else None
        return Response({"count": total, "next_offset": next_offset, "results": serializer.data})


class MonitoringDetailApiView(MonitoringBaseAPIView):
    csv_filename = "monitoring_details.csv"

    def get(self, request):
        org_id, error_response = _resolve_org_id(request)
        if error_response:
            return error_response
        filters = self.get_filters(request, org_id=org_id)
        employee_mapping = _employee_lookup(org_id)
        queryset = filter_monitoring_details(filters)

        def serialize_row(item):
            duration_seconds = 0
            try:
                duration_seconds = int(item["md_total_time_seconds"])
            except (TypeError, ValueError):
                duration_seconds = 0
            return {
                "id": item["id"],
                "date": item["md_date"],
                "employee_id": item["e_id_id"],
                "employee_name": employee_mapping.get(item["e_id_id"], "Unknown"),
                "application": item["md_title"],
                "total_seconds": duration_seconds,
                "formatted_duration": _format_seconds_hhmmss(duration_seconds),
            }

        if self.is_csv(request):
            header = ["date", "employee_id", "employee_name", "application", "total_seconds", "formatted_duration"]
            rows = (
                [
                    item["md_date"],
                    item["e_id_id"],
                    employee_mapping.get(item["e_id_id"], "Unknown"),
                    item["md_title"],
                    item["md_total_time_seconds"],
                    _format_seconds_hhmmss(item["md_total_time_seconds"]),
                ]
                for item in queryset.values("md_date", "e_id_id", "md_title", "md_total_time_seconds")
            )
            return stream_csv_response(self.csv_filename, header, rows)

        limit, offset = _resolve_limit_offset(request)
        total = queryset.count()
        values = queryset.values(
            "id", "md_date", "md_title", "md_total_time_seconds", "e_id_id"
        )[offset : offset + limit]
        serialized = [serialize_row(item) for item in values]
        serializer = MonitoringDetailSerializer(serialized, many=True)
        serializer.is_valid(raise_exception=False)
        next_offset = offset + limit if offset + limit < total else None
        return Response({"count": total, "next_offset": next_offset, "results": serializer.data})


class MonitoringScreenshotsApiView(MonitoringBaseAPIView):
    csv_filename = "monitoring_screenshots.csv"

    def get(self, request):
        org_id, error_response = _resolve_org_id(request)
        if error_response:
            return error_response
        filters = self.get_filters(request, org_id=org_id)
        include_image = request.query_params.get("include_img", "").lower() in {"1", "true", "yes"}
        employee_mapping = _employee_lookup(org_id)
        queryset = filter_screenshots(filters)

        if self.is_csv(request):
            header = ["timestamp", "employee_id", "employee_name"]
            if include_image:
                header.append("image_base64")

            def row_iter():
                for item in queryset.values("ssm_log_ts", "e_id_id", "ssm_img"):
                    row = [item["ssm_log_ts"], item["e_id_id"], employee_mapping.get(item["e_id_id"], "Unknown")]
                    if include_image:
                        row.append(item["ssm_img"])
                    yield row

            return stream_csv_response(self.csv_filename, header, row_iter())

        limit, offset = _resolve_limit_offset(request)
        total = queryset.count()
        values = list(
            queryset.values("id", "ssm_log_ts", "ssm_img", "e_id_id")[offset : offset + limit]
        )
        results = []
        for item in values:
            data = {
                "id": item["id"],
                "timestamp": item["ssm_log_ts"],
                "employee_id": item["e_id_id"],
                "employee_name": employee_mapping.get(item["e_id_id"], "Unknown"),
            }
            if include_image:
                data["image"] = item["ssm_img"]
            results.append(data)
        serializer = MonitoringScreenshotSerializer(results, many=True)
        serializer.is_valid(raise_exception=False)
        next_offset = offset + limit if offset + limit < total else None
        return Response({"count": total, "next_offset": next_offset, "results": serializer.data})


class MonitoringPowerApiView(MonitoringBaseAPIView):
    csv_filename = "monitoring_power.csv"

    def get(self, request):
        org_id, error_response = _resolve_org_id(request)
        if error_response:
            return error_response
        filters = self.get_filters(request, org_id=org_id)
        employee_mapping = _employee_lookup(org_id)
        queryset = filter_power_events(filters)

        if self.is_csv(request):
            header = ["timestamp", "employee_id", "employee_name", "status"]
            rows = (
                [
                    item["pm_log_ts"],
                    item["e_id_id"],
                    employee_mapping.get(item["e_id_id"], "Unknown"),
                    item["pm_status"],
                ]
                for item in queryset.values("pm_log_ts", "e_id_id", "pm_status")
            )
            return stream_csv_response(self.csv_filename, header, rows)

        limit, offset = _resolve_limit_offset(request)
        total = queryset.count()
        values = queryset.values("id", "pm_log_ts", "pm_status", "e_id_id")[offset : offset + limit]
        results = []
        for item in values:
            results.append(
                {
                    "id": item["id"],
                    "timestamp": item["pm_log_ts"],
                    "employee_id": item["e_id_id"],
                    "employee_name": employee_mapping.get(item["e_id_id"], "Unknown"),
                    "status": item["pm_status"],
                }
            )
        serializer = MonitoringPowerSerializer(results, many=True)
        serializer.is_valid(raise_exception=False)
        next_offset = offset + limit if offset + limit < total else None
        return Response({"count": total, "next_offset": next_offset, "results": serializer.data})


class MonitoringSummaryApiView(MonitoringBaseAPIView):
    def get(self, request):
        org_id, error_response = _resolve_org_id(request)
        if error_response:
            return error_response
        filters = self.get_filters(request, org_id=org_id)
        summary = summarize_monitoring(filters)
        summary["total_time_display"] = _format_seconds_hhmmss(summary["total_time_seconds"])
        serializer = MonitoringSummarySerializer(summary)
        return Response(serializer.data)

