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
from rest_framework.test import APITestCase
from rest_framework import status

from rest_framework.test import APIClient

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
       
    def test_api_successful_textbook_issue(self):
            client = APIClient()
            client.force_authenticate(user=self.staff)
            response = client.post(
                "/api/circulation/issue/",
                {
                    "enrollment": self.enrollment.pk,
                    "book_copy": str(self.book_copy.pk),
                    "due_date": self.due_date.isoformat(),
                    "condition": "GOOD",
                    "notes": "Issued in good condition."
                },
                format="json"
            )
    
            self.assertEqual(response.status_code, 201)
            self.assertIn("borrowing_id", response.data)
    
            self.book_copy.refresh_from_db()
            self.assertEqual(
                self.book_copy.status,
                BookCopy.Status.BORROWED
            )    

    def test_api_successful_textbook_return(self):
        self.create_active_borrowing()

        client = APIClient()
        client.force_authenticate(user=self.staff)

        response = client.post(
            "/api/circulation/return/",
            {
                "book_copy": str(self.book_copy.pk),
                "condition": "GOOD",
                "notes": "Returned in good condition."
            },
            format="json"
        )

        self.assertEqual(response.status_code, 200)

        self.book_copy.refresh_from_db()
        self.assertEqual(
            self.book_copy.status,
            BookCopy.Status.AVAILABLE
        )

    def test_api_issue_requires_authentication(self):
        client = APIClient()

        response = client.post(
            "/api/circulation/issue/",
            {},
            format="json"
        )

        self.assertEqual(response.status_code, 401)

    def test_api_return_requires_authentication(self):
        self.create_active_borrowing()

        client = APIClient()

        response = client.post(
            "/api/circulation/return/",
            {
                "book_copy": str(self.book_copy.pk),
                "condition": "GOOD"
            },
            format="json"
        )

        self.assertEqual(response.status_code, 401)

    def test_api_issue_rejects_invalid_condition(self):
        client = APIClient()
        client.force_authenticate(user=self.staff)

        response = client.post(
            "/api/circulation/issue/",
            {
                "enrollment": self.enrollment.pk,
                "book_copy": str(self.book_copy.pk),
                "due_date": self.due_date.isoformat(),
                "condition": "BROKEN"
            },
            format="json"
        )

        self.assertEqual(response.status_code, 400)
        self.assertIn("condition", response.data)
    
    def test_api_issue_rejects_unavailable_copy(self):
        self.book_copy.status = BookCopy.Status.DAMAGED
        self.book_copy.save()

        client = APIClient()
        client.force_authenticate(user=self.staff)

        response = client.post(
            "/api/circulation/issue/",
            {
                "enrollment": self.enrollment.pk,
                "book_copy": str(self.book_copy.pk),
                "due_date": self.due_date.isoformat(),
                "condition": "GOOD",
            },
            format="json",
        )

        self.assertEqual(response.status_code, 400)
        self.assertIn("detail", response.data)


    def test_api_return_rejects_copy_not_borrowed(self):
        client = APIClient()
        client.force_authenticate(user=self.staff)

        response = client.post(
            "/api/circulation/return/",
            {
                "book_copy": str(self.book_copy.pk),
                "condition": "GOOD",
            },
            format="json",
        )

        self.assertEqual(response.status_code, 400)
        self.assertIn("detail", response.data)
        

class TextbookLifecycleIntegrationTests(APITestCase):

    def setUp(self):
        # Create a staff account for authentication.
        self.staff = User.objects.create_user(
            username="integration_staff",
            password="TestPassword123!",
            is_staff=True,
            is_active=True
        )

        # Create supporting academic records.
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

        self.subject = Subject.objects.create(
            name="Mathematics",
            code="MTH"
        )

        # Authenticate through the real login endpoint.
        login_response = self.client.post(
            "/api/auth/login/",
            {
                "username": "integration_staff",
                "password": "TestPassword123!"
            },
            format="json"
        )

        self.assertEqual(
            login_response.status_code,
            status.HTTP_200_OK,
            login_response.data
        )

        self.client.credentials(
            HTTP_AUTHORIZATION=f"Token {login_response.data['token']}"
        )

    def test_complete_textbook_lifecycle(self):

        # 1. Register a student through the API.
        student_response = self.client.post(
            "/api/students/",
            {
                "first_name": "Integration",
                "surname": "Student"
            },
            format="json"
        )

        self.assertEqual(
            student_response.status_code,
            status.HTTP_201_CREATED,
            student_response.data
        )

        student_id = student_response.data["id"]

        self.assertTrue(
            student_response.data["learner_reference"]
        )

        # 2. Enroll the student through the API.
        enrollment_response = self.client.post(
            "/api/enrollments/",
            {
                "student": student_id,
                "academic_year": self.academic_year.id,
                "school_class": self.school_class.id,
                "status": "ACTIVE"
            },
            format="json"
        )

        self.assertEqual(
            enrollment_response.status_code,
            status.HTTP_201_CREATED,
            enrollment_response.data
        )

        enrollment_id = enrollment_response.data["id"]

        # 3. Create a textbook through the API.
        book_response = self.client.post(
            "/api/catalog/books/",
            {
                "title": "Mathematics Grade 10",
                "subject": self.subject.id,
                "grade": self.grade.id
            },
            format="json"
        )

        self.assertEqual(
            book_response.status_code,
            status.HTTP_201_CREATED,
            book_response.data
        )

        book_id = book_response.data["id"]

        self.assertTrue(book_response.data["book_code"])

        # 4. Create a physical copy through the API.
        copy_response = self.client.post(
            "/api/catalog/book-copies/",
            {
                "book": book_id
            },
            format="json"
        )

        self.assertEqual(
            copy_response.status_code,
            status.HTTP_201_CREATED,
            copy_response.data
        )

        copy_id = copy_response.data["id"]

        self.assertTrue(copy_response.data["copy_code"])
        self.assertEqual(
            copy_response.data["status"],
            "AVAILABLE"
        )

        # 5. Issue the textbook through the API.
        due_date = date.today() + timedelta(days=14)

        issue_response = self.client.post(
            "/api/circulation/issue/",
            {
                "enrollment": enrollment_id,
                "book_copy": copy_id,
                "due_date": due_date.isoformat(),
                "condition": "GOOD"
            },
            format="json"
        )

        self.assertEqual(
            issue_response.status_code,
            status.HTTP_201_CREATED,
            issue_response.data
        )

        borrowing = Borrowing.objects.get(
            book_copy_id=copy_id,
            closed_at__isnull=True
        )

        self.assertEqual(borrowing.enrollment_id, enrollment_id)
        self.assertEqual(borrowing.issued_by, self.staff)

        # Verify the copy is now borrowed.
        book_copy = BookCopy.objects.get(pk=copy_id)

        self.assertEqual(
            book_copy.status,
            BookCopy.Status.BORROWED
        )

        self.assertTrue(
            ConditionAssessment.objects.filter(
                borrowing=borrowing,
                stage=ConditionAssessment.Stage.ISSUE,
                condition=ConditionAssessment.Condition.GOOD
            ).exists()
        )

        # 6. Return the textbook through the API.
        return_response = self.client.post(
            "/api/circulation/return/",
            {
                "book_copy": copy_id,
                "condition": "GOOD",
                "notes": "Returned in good condition."
            },
            format="json"
        )

        self.assertEqual(
            return_response.status_code,
            status.HTTP_200_OK,
            return_response.data
        )

        # 7. Verify the final database state.
        borrowing.refresh_from_db()
        book_copy.refresh_from_db()

        self.assertIsNotNone(borrowing.closed_at)

        self.assertEqual(
            book_copy.status,
            BookCopy.Status.AVAILABLE
        )

        self.assertTrue(
            ReturnEvent.objects.filter(
                borrowing=borrowing
            ).exists()
        )

        self.assertTrue(
            ConditionAssessment.objects.filter(
                borrowing=borrowing,
                stage=ConditionAssessment.Stage.RETURN,
                condition=ConditionAssessment.Condition.GOOD
            ).exists()
        )

        # Verify the audit trail.
        self.assertEqual(
            AuditLog.objects.filter(
                action=AuditLog.Action.TEXTBOOK_ISSUED
            ).count(),
            1
        )

        self.assertEqual(
            AuditLog.objects.filter(
                action=AuditLog.Action.TEXTBOOK_RETURNED
            ).count(),
            1
        )

        # Verify there are no outstanding borrowings for this copy.
        self.assertFalse(
            Borrowing.objects.filter(
                book_copy=book_copy,
                closed_at__isnull=True
            ).exists()
        )
