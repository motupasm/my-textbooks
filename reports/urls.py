from django.urls import path

from reports.views import (
    OverdueBorrowingListView,
    OutstandingBorrowingListView,InventorySummaryView
)


urlpatterns = [
    path(
        "overdue/",
        OverdueBorrowingListView.as_view(),
        name="overdue-borrowings",
    ),
    path(
        "outstanding/",
        OutstandingBorrowingListView.as_view(),
        name="outstanding-borrowings",
    ),
    path(
    "inventory/",
    InventorySummaryView.as_view(),
    name="inventory-summary",
),
]
