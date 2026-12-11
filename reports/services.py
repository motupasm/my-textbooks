from django.db.models import Count
from django.utils import timezone

from catalog.models import BookCopy
from circulation.models import Borrowing, ReturnEvent

def get_overdue_borrowings():
    today = timezone.localdate()

    return (
        Borrowing.objects
        .filter(
            closed_at__isnull=True,
            due_date__lt=today,
        )
        .select_related(
            "enrollment__student",
            "enrollment__academic_year",
            "enrollment__school_class",
            "book_copy__book",
            "issued_by",
        )
        .order_by("due_date")
    )
def get_outstanding_borrowings():
    return (
        Borrowing.objects
        .filter(closed_at__isnull=True)
        .select_related(
            "enrollment__student",
            "enrollment__academic_year",
            "enrollment__school_class",
            "book_copy__book",
            "issued_by",
        )
        .order_by("due_date")
    )
    
def get_inventory_summary():
    counts = {
        item["status"]: item["total"]
        for item in (
            BookCopy.objects
            .values("status")
            .annotate(total=Count("id"))
        )
    }

    return {
        "total_copies": sum(counts.values()),
        "by_status": [
            {
                "status": status,
                "total": counts.get(status, 0),
            }
            for status, label in BookCopy.Status.choices
        ],
    }
    
def get_circulation_summary(start_date, end_date):
    issued = Borrowing.objects.filter(
        issued_at__date__range=(start_date, end_date)
    ).count()

    returned = ReturnEvent.objects.filter(
        returned_at__date__range=(start_date, end_date)
    ).count()

    return {
        "start_date": start_date,
        "end_date": end_date,
        "total_issued": issued,
        "total_returned": returned,
    }