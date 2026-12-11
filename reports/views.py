from rest_framework.generics import ListAPIView
from reports.serializers import OverdueBorrowingSerializer
from reports.services import get_overdue_borrowings
from rest_framework.generics import ListAPIView

from reports.serializers import (
    OverdueBorrowingSerializer,
    OutstandingBorrowingSerializer,
)

from reports.services import (
    get_overdue_borrowings,
    get_outstanding_borrowings,
)

from rest_framework.views import APIView
from rest_framework.response import Response
from reports.serializers import InventorySummarySerializer
from reports.services import get_inventory_summary
from rest_framework.exceptions import ValidationError
from reports.serializers import CirculationSummarySerializer
from reports.services import get_circulation_summary
from rest_framework import serializers


class BorrowingReportFilterMixin:

    def filter_queryset(self, queryset):
        queryset = super().filter_queryset(queryset)

        academic_year = self.request.query_params.get("academic_year")
        school_class = self.request.query_params.get("school_class")
        grade = self.request.query_params.get("grade")

        if academic_year:
            queryset = queryset.filter(
                enrollment__academic_year_id=academic_year
            )

        if school_class:
            queryset = queryset.filter(
                enrollment__school_class_id=school_class
            )

        if grade:
            queryset = queryset.filter(
                enrollment__school_class__grade_id=grade
            )

        return queryset
    
class OverdueBorrowingListView(BorrowingReportFilterMixin,ListAPIView):
    serializer_class = OverdueBorrowingSerializer

    def get_queryset(self):
        return get_overdue_borrowings()

class OutstandingBorrowingListView(BorrowingReportFilterMixin,ListAPIView):
    serializer_class = OutstandingBorrowingSerializer

    def get_queryset(self):
        return get_outstanding_borrowings()

class InventorySummaryView(APIView):

    def get(self, request):
        data = get_inventory_summary()
        serializer = InventorySummarySerializer(data)
        return Response(serializer.data)

class CirculationSummaryView(APIView):

    def get(self, request):
        params = serializers.Serializer(data=request.query_params)
        params.fields["start_date"] = serializers.DateField()
        params.fields["end_date"] = serializers.DateField()

        if not params.is_valid():
            raise ValidationError(params.errors)

        start_date = params.validated_data["start_date"]
        end_date = params.validated_data["end_date"]

        if start_date > end_date:
            raise ValidationError(
                {"end_date": "End date cannot be before start date."}
            )

        data = get_circulation_summary(start_date, end_date)
        result = CirculationSummarySerializer(data)
        return Response(result.data)



