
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

class OverdueBorrowingListView(ListAPIView):
    serializer_class = OverdueBorrowingSerializer

    def get_queryset(self):
        return get_overdue_borrowings()

class OverdueBorrowingListView(ListAPIView):
    serializer_class = OverdueBorrowingSerializer

    def get_queryset(self):
        return get_overdue_borrowings()


class OutstandingBorrowingListView(ListAPIView):
    serializer_class = OutstandingBorrowingSerializer

    def get_queryset(self):
        return get_outstanding_borrowings()
