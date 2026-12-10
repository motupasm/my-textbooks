from django.db import transaction
from django.utils import timezone
from django.core.exceptions import ValidationError

from academics.models import Enrollment
from catalog.models import BookCopy
from circulation.models import Borrowing, ConditionAssessment,ReturnEvent

from audit.models import AuditLog

@transaction.atomic
def issue_textbook(*,enrollment,book_copy,issued_by,due_date,condition,notes=""):
    locked_enrollment = (Enrollment.objects.select_for_update().select_related("student").get(pk = enrollment.pk))
    locked_copy = (BookCopy.objects.select_for_update().select_related("book").get(pk=book_copy.pk))
    
    if not locked_enrollment.student.is_active:
        raise ValidationError("This learner is inactive.")
    if locked_enrollment.status != Enrollment.Status.ACTIVE:
        raise ValidationError("This learner does not have an active enrollment")
    if locked_copy.status != BookCopy.Status.AVAILABLE:
        raise ValidationError("This textbook copy is not available for borrowing")
    if due_date <= timezone.localdate():
        raise ValidationError("The due date must be in the future.")
    
    already_borrowed = Borrowing.objects.filter(enrollment=locked_enrollment,book_copy__book=locked_copy.book,closed_at__isnull=True).exists()
    
    if already_borrowed:
        raise ValidationError(
            "This learner already has an active borrowing "
            "for this textbook title."
        )
        
    valid_conditions = ConditionAssessment.Condition.values
    
    if condition not in valid_conditions:
        raise ValidationError(
            "Invalid textbook condition."
        )
        
    borrowing = Borrowing.objects.create(
        enrollment=locked_enrollment,
        book_copy=locked_copy,
        issued_by=issued_by,
        due_date=due_date
    )
    ConditionAssessment.objects.create(
        borrowing=borrowing,
        assessed_by=issued_by,
        stage=ConditionAssessment.Stage.ISSUE,
        condition=condition,
        notes=notes
    )
    locked_copy.status = BookCopy.Status.BORROWED
    locked_copy.save(update_fields=["status", "updated_at"])
    
    AuditLog.objects.create(
        actor=issued_by,
        action=AuditLog.Action.TEXTBOOK_ISSUED,
        description="A textbook copy was issued to a learner.",
        entity_type="Borrowing",
        entity_id=str(borrowing.pk),
        metadata={
            "copy_code": locked_copy.copy_code,
            "condition": condition,
            "due_date": due_date.isoformat(),
        }
    )
    
    return borrowing
    
@transaction.atomic
def return_textbook(*,book_copy,received_by,condition,notes=""):
    locked_copy = (
        BookCopy.objects.select_for_update().get(pk=book_copy.pk)
    )
    
    borrowing = (
        Borrowing.objects.select_for_update().filter(
            book_copy=locked_copy,closed_at__isnull=True
        ).first()
    )
    
    if borrowing is None:
        raise ValidationError(
            "This textbook copy has no active borrowing."
        )
        
    valid_conditions = ConditionAssessment.Condition.values
    
    if condition not in valid_conditions:
        raise ValidationError(
            "Invalid textbook condition."
        )
        
    if condition in [
        ConditionAssessment.Condition.DAMAGED,
        ConditionAssessment.Condition.UNUSABLE
    ]:
        new_status = BookCopy.Status.DAMAGED
    else:
        new_status = BookCopy.Status.AVAILABLE
        
    return_event = ReturnEvent.objects.create(
        borrowing=borrowing,
        received_by = received_by,
        notes=notes
    )
    ConditionAssessment.objects.create(
        borrowing=borrowing,
        assessed_by = received_by,
        stage = ConditionAssessment.Stage.RETURN,
        condition=condition,
        notes=notes
    )
    
    borrowing.closed_at = timezone.now()
    borrowing.save(update_fields=["closed_at"])
            
    locked_copy.status = new_status
    locked_copy.save(update_fields=["status" , "updated_at"])
    
    AuditLog.objects.create(
        actor=received_by,
        action=AuditLog.Action.TEXTBOOK_RETURNED,
        description="A textbook copy was returned by a learner.",
        entity_type="Borrowing",
        entity_id=str(borrowing.pk),
        metadata={
            "copy_code": locked_copy.copy_code,
            "condition": condition,
            "new_copy_status": new_status,
        }
    )
    
    return return_event