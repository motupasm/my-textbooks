
from datetime import timedelta

from django.test import TestCase
from django.contrib.auth import get_user_model
from django.utils import timezone
from rest_framework.test import APIClient

from people.models import Student
from academics.models import AcademicYear, Grade, SchoolClass, Enrollment
from catalog.models import Subject,BookCopy
from catalog.services import create_book, create_book_copy
from circulation.services import issue_textbook, return_textbook

from circulation.models import ReturnEvent


User = get_user_model()


class OverdueReportTests(TestCase):

    def setUp(self):
        self.client = APIClient()

        self.staff = User.objects.create_user(
            username="staff1",
            password="testpassword123",
            is_staff=True
        )

        self.student = Student.objects.create(
            first_name="John",
            surname="Doe"
        )

        self.academic_year = AcademicYear.objects.create(
            year=2027,
            start_date=timezone.localdate().replace(month=1, day=1),
            end_date=timezone.localdate().replace(month=12, day=31),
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

    
    def create_issued_copy(self, due_date):
        copy = create_book_copy(book=self.book)

        borrowing = issue_textbook(
            enrollment=self.enrollment,
            book_copy=copy,
            issued_by=self.staff,
            due_date=timezone.localdate() + timedelta(days=14),
            condition="GOOD"
        )

        borrowing.due_date = due_date
        borrowing.save(update_fields=["due_date"])

        return copy, borrowing


    def test_overdue_borrowing_appears_in_report(self):
        yesterday = timezone.localdate() - timedelta(days=1)
        self.create_issued_copy(yesterday)

        self.client.force_authenticate(user=self.staff)

        response = self.client.get("/api/reports/overdue/")

        self.assertEqual(response.status_code, 200)
        self.assertEqual(len(response.data), 1)
        self.assertEqual(response.data[0]["days_overdue"], 1)
        self.assertEqual(
            response.data[0]["learner_reference"],
            self.student.learner_reference
        )

    def test_due_today_does_not_appear(self):
        self.create_issued_copy(timezone.localdate())

        self.client.force_authenticate(user=self.staff)

        response = self.client.get("/api/reports/overdue/")

        self.assertEqual(response.status_code, 200)
        self.assertEqual(len(response.data), 0)

    def test_returned_overdue_borrowing_does_not_appear(self):
        yesterday = timezone.localdate() - timedelta(days=1)
        copy, borrowing = self.create_issued_copy(yesterday)

        return_textbook(
            book_copy=copy,
            received_by=self.staff,
            condition="GOOD"
        )

        self.client.force_authenticate(user=self.staff)

        response = self.client.get("/api/reports/overdue/")

        self.assertEqual(response.status_code, 200)
        self.assertEqual(len(response.data), 0)

    def test_future_due_borrowing_does_not_appear(self):
        future_date = timezone.localdate() + timedelta(days=7)
        self.create_issued_copy(future_date)

        self.client.force_authenticate(user=self.staff)

        response = self.client.get("/api/reports/overdue/")

        self.assertEqual(response.status_code, 200)
        self.assertEqual(len(response.data), 0)

    def test_unauthenticated_user_cannot_access_report(self):
        response = self.client.get("/api/reports/overdue/")

        self.assertEqual(response.status_code, 401)
        
    
    def test_outstanding_report_includes_not_overdue_borrowing(self):
        future_date = timezone.localdate() + timedelta(days=7)
        self.create_issued_copy(future_date)

        self.client.force_authenticate(user=self.staff)

        response = self.client.get("/api/reports/outstanding/")

        self.assertEqual(response.status_code, 200)
        self.assertEqual(len(response.data), 1)
        self.assertFalse(response.data[0]["is_overdue"])


    def test_outstanding_report_includes_overdue_borrowing(self):
        yesterday = timezone.localdate() - timedelta(days=1)
        self.create_issued_copy(yesterday)

        self.client.force_authenticate(user=self.staff)

        response = self.client.get("/api/reports/outstanding/")

        self.assertEqual(response.status_code, 200)
        self.assertEqual(len(response.data), 1)
        self.assertTrue(response.data[0]["is_overdue"])


    def test_outstanding_report_excludes_returned_borrowing(self):
        future_date = timezone.localdate() + timedelta(days=7)
        copy, borrowing = self.create_issued_copy(future_date)

        from circulation.services import return_textbook

        return_textbook(
            book_copy=copy,
            received_by=self.staff,
            condition="GOOD"
        )

        self.client.force_authenticate(user=self.staff)

        response = self.client.get("/api/reports/outstanding/")

        self.assertEqual(response.status_code, 200)
        self.assertEqual(len(response.data), 0)
    
    def test_inventory_summary_returns_all_statuses(self):
        self.client.force_authenticate(user=self.staff)

        response = self.client.get("/api/reports/inventory/")

        self.assertEqual(response.status_code, 200)
        self.assertIn("total_copies", response.data)
        self.assertIn("by_status", response.data)

        returned_statuses = {
            item["status"] for item in response.data["by_status"]
        }

        expected_statuses = {
            status for status, label in BookCopy.Status.choices
        }

        self.assertEqual(returned_statuses, expected_statuses)


    def test_inventory_summary_counts_copies_correctly(self):
        create_book_copy(book=self.book)
        create_book_copy(book=self.book)

        self.client.force_authenticate(user=self.staff)

        response = self.client.get("/api/reports/inventory/")

        self.assertEqual(response.status_code, 200)
        self.assertEqual(response.data["total_copies"], 2)

        available = next(
            item for item in response.data["by_status"]
            if item["status"] == "AVAILABLE"
        )

        self.assertEqual(available["total"], 2)


    def test_unauthenticated_user_cannot_access_inventory_report(self):
        response = self.client.get("/api/reports/inventory/")

        self.assertEqual(response.status_code, 401)
        

    def test_circulation_summary_counts_issued_and_returned(self):
        start_date = timezone.localdate() - timedelta(days=7)
        end_date = timezone.localdate() + timedelta(days=7)

        copy, borrowing = self.create_issued_copy(
            timezone.localdate() + timedelta(days=14)
        )

        return_textbook(
            book_copy=copy,
            received_by=self.staff,
            condition="GOOD"
        )

        self.client.force_authenticate(user=self.staff)

        response = self.client.get(
            "/api/reports/circulation-summary/",
            {
                "start_date": start_date,
                "end_date": end_date,
            }
        )

        self.assertEqual(response.status_code, 200)
        self.assertEqual(response.data["total_issued"], 1)
        self.assertEqual(response.data["total_returned"], 1)
        self.assertEqual(
            response.data["start_date"],
            str(start_date)
        )
        self.assertEqual(
            response.data["end_date"],
            str(end_date)
        )

    def test_circulation_summary_excludes_records_outside_date_range(self):
        copy, borrowing = self.create_issued_copy(
            timezone.localdate() + timedelta(days=14)
        )

        return_textbook(
            book_copy=copy,
            received_by=self.staff,
            condition="GOOD"
        )

        self.client.force_authenticate(user=self.staff)

        yesterday = timezone.localdate() - timedelta(days=1)

        response = self.client.get(
            "/api/reports/circulation-summary/",
            {
                "start_date": yesterday,
                "end_date": yesterday,
            }
        )

        self.assertEqual(response.status_code, 200)
        self.assertEqual(response.data["total_issued"], 0)
        self.assertEqual(response.data["total_returned"], 0)
        
    
    def test_overdue_report_filters_by_academic_year(self):
        yesterday = timezone.localdate() - timedelta(days=1)
        self.create_issued_copy(yesterday)

        self.client.force_authenticate(user=self.staff)

        response = self.client.get(
            "/api/reports/overdue/",
            {"academic_year": self.academic_year.id + 999}
        )

        self.assertEqual(response.status_code, 200)
        self.assertEqual(len(response.data), 0)

    def test_overdue_report_filters_by_school_class(self):
        yesterday = timezone.localdate() - timedelta(days=1)
        self.create_issued_copy(yesterday)

        self.client.force_authenticate(user=self.staff)

        response = self.client.get(
            "/api/reports/overdue/",
            {"school_class": self.school_class.id + 999}
        )

        self.assertEqual(response.status_code, 200)
        self.assertEqual(len(response.data), 0)

    def test_overdue_report_filters_by_grade(self):
        yesterday = timezone.localdate() - timedelta(days=1)
        self.create_issued_copy(yesterday)

        self.client.force_authenticate(user=self.staff)

        response = self.client.get(
            "/api/reports/overdue/",
            {"grade": self.grade.id + 999}
        )

        self.assertEqual(response.status_code, 200)
        self.assertEqual(len(response.data), 0)



