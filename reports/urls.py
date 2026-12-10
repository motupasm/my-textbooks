
from django.urls import path

from reports.views import OverdueBorrowingListView


urlpatterns = [
    path("overdue/", OverdueBorrowingListView.as_view(), name="overdue-borrowings"),
]
