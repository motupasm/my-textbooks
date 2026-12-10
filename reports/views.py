
from rest_framework.generics import ListAPIView

from reports.serializers import OverdueBorrowingSerializer
from reports.services import get_overdue_borrowings


class OverdueBorrowingListView(ListAPIView):
    serializer_class = OverdueBorrowingSerializer

    def get_queryset(self):
        return get_overdue_borrowings()
