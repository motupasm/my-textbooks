from rest_framework.generics import ListAPIView
from rest_framework.views import APIView
from rest_framework.response import Response

from reports.serializers import (
    OverdueBorrowingSerializer,
    OutstandingBorrowingSerializer,
    InventorySummarySerializer,
    CirculationSummarySerializer,
    CirculationSummaryQuerySerializer,
)

from reports.services import (
    get_overdue_borrowings,
    get_outstanding_borrowings,
    get_inventory_summary,
    get_circulation_summary,
)
from drf_spectacular.utils import extend_schema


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

    @extend_schema(
    responses=InventorySummarySerializer,
)
    def get(self, request):
        data = get_inventory_summary()
        serializer = InventorySummarySerializer(data)
        return Response(serializer.data)

class CirculationSummaryView(APIView):

    @extend_schema(
    parameters=[CirculationSummaryQuerySerializer],
    responses=CirculationSummarySerializer,
)
    def get(self, request):
        params = CirculationSummaryQuerySerializer(
            data=request.query_params
        )

        params.is_valid(raise_exception=True)

        start_date = params.validated_data["start_date"]
        end_date = params.validated_data["end_date"]

        data = get_circulation_summary(
            start_date=start_date,
            end_date=end_date,
        )

        serializer = CirculationSummarySerializer(data)

        return Response(serializer.data)



