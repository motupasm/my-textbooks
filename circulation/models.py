from django.db import models
import uuid
from django.conf import settings
from django.utils import timezone


from academics.models import Enrollment
from catalog.models import BookCopy

class Borrowing(models.Model):
    id = models.UUIDField(
        primary_key=True,
        default=uuid.uuid4,editable=False
    )
    enrollment = models.ForeignKey(Enrollment , on_delete=models.PROTECT , related_name="borrowings")
    issued_by = models.ForeignKey(settings.AUTH_USER_MODEL,on_delete=models.PROTECT, related_name="issued_borrowings")
    book_copy = models.ForeignKey(
        BookCopy,
        on_delete=models.PROTECT,
        related_name="borrowings"
    )
    issued_at = models.DateTimeField(auto_now_add=True)
    due_date = models.DateField()
    closed_at = models.DateTimeField(null=True,blank=True)
    
    class Meta:
        ordering = ["-issued_at"]
        
        indexes = [
            models.Index(
                fields=["enrollment", "closed_at"],
                name="borrow_enroll_closed_idx"
            )
        ]
        constraints = [
            models.UniqueConstraint(
                fields=["book_copy"],
                condition=models.Q(closed_at__isnull=True),
                name="unique_active_borrowing_per_copy"
            )
        ]
        
    def __str__(self):
        return f"{self.book_copy.copy_code} - {self.enrollment.student}" 
    
    @property
    def is_overdue(self):
        return(
            self.closed_at is None and self.due_date < timezone.localdate()
        )
        

class ReturnEvent(models.Model):

    borrowing = models.OneToOneField(
        Borrowing,
        on_delete=models.PROTECT,
        related_name="return_event"
    )

    received_by = models.ForeignKey(
        settings.AUTH_USER_MODEL,
        on_delete=models.PROTECT,
        related_name="received_returns"
    )

    returned_at = models.DateTimeField(auto_now_add=True)

    notes = models.TextField(blank=True)

    def __str__(self):
        return f"Return: {self.borrowing.book_copy.copy_code}"


class ConditionAssessment(models.Model):

    class Stage(models.TextChoices):
        ISSUE = "ISSUE", "At Issue"
        RETURN = "RETURN", "At Return"

    class Condition(models.TextChoices):
        NEW = "NEW", "New"
        GOOD = "GOOD", "Good"
        FAIR = "FAIR", "Fair"
        DAMAGED = "DAMAGED", "Damaged"
        UNUSABLE = "UNUSABLE", "Unusable"

    borrowing = models.ForeignKey(
        Borrowing,
        on_delete=models.PROTECT,
        related_name="condition_assessments"
    )

    assessed_by = models.ForeignKey(
        settings.AUTH_USER_MODEL,
        on_delete=models.PROTECT,
        related_name="condition_assessments"
    )

    stage = models.CharField(
        max_length=10,
        choices=Stage.choices
    )

    condition = models.CharField(
        max_length=10,
        choices=Condition.choices
    )

    notes = models.TextField(blank=True)

    assessed_at = models.DateTimeField(auto_now_add=True)

    class Meta:
        constraints = [
            models.UniqueConstraint(
                fields=["borrowing", "stage"],
                name="unique_condition_assessment_per_stage"
            )
        ]

    def __str__(self):
        return (
            f"{self.borrowing.book_copy.copy_code} - "
            f"{self.stage}: {self.condition}"
        )

