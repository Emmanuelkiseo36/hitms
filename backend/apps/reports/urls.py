from django.urls import path

from .views import ReportExportView, ReportSummaryView

urlpatterns = [
    path('reports/summary/', ReportSummaryView.as_view(), name='report-summary'),
    path('reports/export/', ReportExportView.as_view(), name='report-export'),
]
