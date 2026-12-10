from datetime import date, timedelta

from django.test import TestCase
from django.contrib.auth import get_user_model
from django.core.exceptions import ValidationError

from people.models import Student
from academics.models import AcademicYear, Grade, SchoolClass, Enrollment
from catalog.models import Subject, BookCopy
from catalog.services import create_book, create_book_copy
from circulation.models import Borrowing, ConditionAssessment,ReturnEvent
from circulation.services import issue_textbook, return_textbook
from audit.models import AuditLog

User = get_user_model()

class IssueTextbookTests(TestCase):

    def setUp(self):
        self.staff = User.objects.create_user(
            username="staff1",
            password="testpassword123"
        )

        self.student = Student.objects.create(
            first_name="John",
            surname="Doe"
        )

        self.academic_year = AcademicYear.objects.create(
            year=2027,
            start_date=date(2027, 1, 1),
            end_date=date(2027, 12, 31),
            is_active=True
        )

        self.grade = Grade.objects.create(
            name="Grade 10",
            level=10
        )

        self.school_class = SchoolClass.objects.create(
            name="10A",
            grade=self.grade,
            academic_year=self.academic_year
        )

        self.enrollment = Enrollment.objects.create(
            student=self.student,
            academic_year=self.academic_year,
            school_class=self.school_class,
            status=Enrollment.Status.ACTIVE
        )

        self.subject = Subject.objects.create(
            name="Mathematics",
            code="MTH"
        )

        self.book = create_book(
            title="Mathematics Grade 10",
            subject=self.subject,
            grade=self.grade
        )

        self.book_copy = create_book_copy(
            book=self.book
        )

        self.due_date = date.today() + timedelta(days=14)
        
    def test_successful_textbook_issue(self):
        borrowing = issue_textbook(
            enrollment=self.enrollment,
            book_copy=self.book_copy,
            issued_by=self.staff,
            due_date=self.due_date,
            condition=ConditionAssessment.Condition.GOOD
        )

        self.assertIsNotNone(borrowing.pk)

        self.book_copy.refresh_from_db()

        self.assertEqual(
            self.book_copy.status,
            BookCopy.Status.BORROWED
        )

        self.assertTrue(
            ConditionAssessment.objects.filter(
                borrowing=borrowing,
                stage=ConditionAssessment.Stage.ISSUE,
                condition=ConditionAssessment.Condition.GOOD
            ).exists()
        )
    def test_learner_cannot_borrow_same_title_twice(self):

        issue_textbook(
            enrollment=self.enrollment,
            book_copy=self.book_copy,
            issued_by=self.staff,
            due_date=self.due_date,
            condition=ConditionAssessment.Condition.GOOD
        )

        second_copy = create_book_copy(book=self.book)

        with self.assertRaises(ValidationError):
            issue_textbook(
                enrollment=self.enrollment,
                book_copy=second_copy,
                issued_by=self.staff,
                due_date=self.due_date,
                condition=ConditionAssessment.Condition.GOOD
            )
            
    def test_learner_can_borrow_different_titles(self):

        issue_textbook(
            enrollment=self.enrollment,
            book_copy=self.book_copy,
            issued_by=self.staff,
            due_date=self.due_date,
            condition=ConditionAssessment.Condition.GOOD
        )

        english = Subject.objects.create(
            name="English",
            code="ENG"
        )

        english_book = create_book(
            title="English Grade 10",
            subject=english,
            grade=self.grade
        )

        english_copy = create_book_copy(book=english_book)

        borrowing = issue_textbook(
            enrollment=self.enrollment,
            book_copy=english_copy,
            issued_by=self.staff,
            due_date=self.due_date,
            condition=ConditionAssessment.Condition.GOOD
        )

        self.assertIsNotNone(borrowing.pk)
        
    def test_unavailable_copy_cannot_be_issued(self):

        self.book_copy.status = BookCopy.Status.DAMAGED
        self.book_copy.save()

        with self.assertRaises(ValidationError):
            issue_textbook(
                enrollment=self.enrollment,
                book_copy=self.book_copy,
                issued_by=self.staff,
                due_date=self.due_date,
                condition=ConditionAssessment.Condition.GOOD
            )

        self.assertEqual(
            Borrowing.objects.count(),
            0
        )    
    
    def test_inactive_learner_cannot_borrow(self):
        self.student.is_active = False
        self.student.save()

        with self.assertRaises(ValidationError):
            issue_textbook(
                enrollment=self.enrollment,
                book_copy=self.book_copy,
                issued_by=self.staff,
                due_date=self.due_date,
                condition=ConditionAssessment.Condition.GOOD
            )

        self.assertEqual(Borrowing.objects.count(), 0)
    
    def test_inactive_enrollment_cannot_borrow(self):
        self.enrollment.status = Enrollment.Status.COMPLETED
        self.enrollment.save()

        with self.assertRaises(ValidationError):
            issue_textbook(
                enrollment=self.enrollment,
                book_copy=self.book_copy,
                issued_by=self.staff,
                due_date=self.due_date,
                condition=ConditionAssessment.Condition.GOOD
            )

        self.assertEqual(Borrowing.objects.count(), 0)
        
    def test_due_date_must_be_in_future(self):
        invalid_due_date = date.today()

        with self.assertRaises(ValidationError):
            issue_textbook(
                enrollment=self.enrollment,
                book_copy=self.book_copy,
                issued_by=self.staff,
                due_date=invalid_due_date,
                condition=ConditionAssessment.Condition.GOOD
            )

        self.assertEqual(Borrowing.objects.count(), 0)
        
    def create_active_borrowing(self):
        return issue_textbook(
            enrollment=self.enrollment,
            book_copy=self.book_copy,
            issued_by=self.staff,
            due_date=self.due_date,
            condition=ConditionAssessment.Condition.GOOD
        )
        
    def test_successful_textbook_return(self):
        borrowing = self.create_active_borrowing()

        return_event = return_textbook(
            book_copy=self.book_copy,
            received_by=self.staff,
            condition=ConditionAssessment.Condition.GOOD
        )

        borrowing.refresh_from_db()
        self.book_copy.refresh_from_db()

        self.assertIsNotNone(borrowing.closed_at)

        self.assertEqual(
            self.book_copy.status,
            BookCopy.Status.AVAILABLE
        )

        self.assertTrue(
            ConditionAssessment.objects.filter(
                borrowing=borrowing,
                stage=ConditionAssessment.Stage.RETURN,
                condition=ConditionAssessment.Condition.GOOD
            ).exists()
        )

        self.assertEqual(return_event.borrowing, borrowing)
        
    def test_damaged_textbook_returned_as_damaged(self):
        borrowing = self.create_active_borrowing()

        return_textbook(
            book_copy=self.book_copy,
            received_by=self.staff,
            condition=ConditionAssessment.Condition.DAMAGED,
            notes="Cover torn and pages damaged."
        )

        borrowing.refresh_from_db()
        self.book_copy.refresh_from_db()

        self.assertIsNotNone(borrowing.closed_at)

        self.assertEqual(
            self.book_copy.status,
            BookCopy.Status.DAMAGED
        )

        self.assertTrue(
            ConditionAssessment.objects.filter(
                borrowing=borrowing,
                stage=ConditionAssessment.Stage.RETURN,
                condition=ConditionAssessment.Condition.DAMAGED
            ).exists()
        )
    def test_textbook_cannot_be_returned_twice(self):
        self.create_active_borrowing()

        return_textbook(
            book_copy=self.book_copy,
            received_by=self.staff,
            condition=ConditionAssessment.Condition.GOOD
        )

        with self.assertRaises(ValidationError):
            return_textbook(
                book_copy=self.book_copy,
                received_by=self.staff,
                condition=ConditionAssessment.Condition.GOOD
            )

        self.assertEqual(ReturnEvent.objects.count(), 1)
    
    def test_invalid_return_condition_is_rejected(self):
        borrowing = self.create_active_borrowing()

        with self.assertRaises(ValidationError):
            return_textbook(
                book_copy=self.book_copy,
                received_by=self.staff,
                condition="BROKEN"
            )

        borrowing.refresh_from_db()
        self.book_copy.refresh_from_db()

        self.assertIsNone(borrowing.closed_at)

        self.assertEqual(
            self.book_copy.status,
            BookCopy.Status.BORROWED
        )

        self.assertEqual(ReturnEvent.objects.count(), 0)
    
    def test_issuing_textbook_creates_audit_log(self):
        borrowing = self.create_active_borrowing()

        audit = AuditLog.objects.get(
            action=AuditLog.Action.TEXTBOOK_ISSUED
        )

        self.assertEqual(audit.actor, self.staff)
        self.assertEqual(audit.entity_type, "Borrowing")
        self.assertEqual(audit.entity_id, str(borrowing.pk))
        self.assertEqual(
            audit.metadata["copy_code"],
            self.book_copy.copy_code
        )
        self.assertEqual(AuditLog.objects.count(), 1)
    
    def test_returning_textbook_creates_audit_log(self):
            borrowing = self.create_active_borrowing()
    
            return_textbook(
                book_copy=self.book_copy,
                received_by=self.staff,
                condition=ConditionAssessment.Condition.GOOD
            )
    
            audit = AuditLog.objects.get(
                action=AuditLog.Action.TEXTBOOK_RETURNED
            )
    
            self.assertEqual(audit.actor, self.staff)
            self.assertEqual(audit.entity_type, "Borrowing")
            self.assertEqual(audit.entity_id, str(borrowing.pk))
            self.assertEqual(
                audit.metadata["copy_code"],
                self.book_copy.copy_code
            )
            self.assertEqual(AuditLog.objects.count(), 2)
    
    def test_failed_issue_does_not_create_audit_log(self):
        self.book_copy.status = BookCopy.Status.DAMAGED
        self.book_copy.save()

        with self.assertRaises(ValidationError):
            issue_textbook(
                enrollment=self.enrollment,
                book_copy=self.book_copy,
                issued_by=self.staff,
                due_date=self.due_date,
                condition=ConditionAssessment.Condition.GOOD
            )

        self.assertEqual(AuditLog.objects.count(), 0)
        
    def test_failed_return_does_not_create_audit_log(self):
        with self.assertRaises(ValidationError):
            return_textbook(
                book_copy=self.book_copy,
                received_by=self.staff,
                condition=ConditionAssessment.Condition.GOOD
            )

        self.assertEqual(AuditLog.objects.count(), 0)