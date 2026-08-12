from django.http import HttpResponse
from rest_framework.response import Response
from rest_framework.views import APIView

from apps.core.permissions import permission_required

from .services import (
    generate_alerts_csv,
    generate_devices_csv,
    generate_devices_excel,
    generate_devices_pdf,
    generate_maintenance_csv,
    get_report_summary,
)


class ReportSummaryView(APIView):
    permission_classes = [permission_required('reports.view')]

    def get(self, request):
        return Response(get_report_summary())


class ReportExportView(APIView):
    permission_classes = [permission_required('reports.generate')]

    def get(self, request):
        report_type = request.query_params.get('type', 'devices')
        fmt = request.query_params.get('export_format', 'csv')

        generators = {
            'devices': {
                'csv': (generate_devices_csv, 'text/csv', 'devices.csv'),
                'excel': (generate_devices_excel, 'application/vnd.openxmlformats-officedocument.spreadsheetml.sheet', 'devices.xlsx'),
                'pdf': (generate_devices_pdf, 'application/pdf', 'devices.pdf'),
            },
            'alerts': {
                'csv': (generate_alerts_csv, 'text/csv', 'alerts.csv'),
            },
            'maintenance': {
                'csv': (generate_maintenance_csv, 'text/csv', 'maintenance.csv'),
            },
        }

        if report_type not in generators or fmt not in generators[report_type]:
            return Response({'error': 'invalid_report', 'message': 'Invalid report type or format.'}, status=400)

        gen, content_type, filename = generators[report_type][fmt]
        content = gen()

        response = HttpResponse(content, content_type=content_type)
        response['Content-Disposition'] = f'attachment; filename="{filename}"'
        return response
