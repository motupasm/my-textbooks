from django.urls import path

from reports.views import (
    OverdueBorrowingListView,
    OutstandingBorrowingListView,
    InventorySummaryView,
    CirculationSummaryView,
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
    path(
        "circulation-summary/",
        CirculationSummaryView.as_view(),
        name="circulation-summary",
    ),
]