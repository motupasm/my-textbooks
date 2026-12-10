
from django.test import TestCase
from django.core.exceptions import ValidationError

from people.models import Student
from .models import AcademicYear, Grade, SchoolClass, Enrollment

from django.contrib.auth import get_user_model
from rest_framework import status
from rest_framework.test import APITestCase

class EnrollmentTests(TestCase):

    def setUp(self):
        # Create two academic years
        self.year_2027 = AcademicYear.objects.create(
            year=2027,
            start_date="2027-01-15",
            end_date="2027-12-10",
        )

        self.year_2028 = AcademicYear.objects.create(
            year=2028,
            start_date="2028-01-15",
            end_date="2028-12-10",
        )

        # Create a grade
        self.grade = Grade.objects.create(
            name="Grade 10",
            level=10,
        )

        # Create classes for both years
        self.class_2027 = SchoolClass.objects.create(
            name="A",
            grade=self.grade,
            academic_year=self.year_2027,
        )

        self.class_2028 = SchoolClass.objects.create(
            name="A",
            grade=self.grade,
            academic_year=self.year_2028,
        )

        # Create a learner
        self.student = Student.objects.create(
            first_name="Test",
            surname="Learner",
        )

    def test_valid_enrollment(self):
        enrollment = Enrollment(
            student=self.student,
            academic_year=self.year_2027,
            school_class=self.class_2027,
        )

        enrollment.full_clean()
        enrollment.save()

        self.assertEqual(Enrollment.objects.count(), 1)

    def test_enrollment_rejects_mismatched_academic_year(self):
        enrollment = Enrollment(
            student=self.student,
            academic_year=self.year_2027,
            school_class=self.class_2028,
        )

        with self.assertRaises(ValidationError):
            enrollment.full_clean()

    def test_student_cannot_enroll_twice_in_same_year(self):
        Enrollment.objects.create(
            student=self.student,
            academic_year=self.year_2027,
            school_class=self.class_2027,
        )

        duplicate = Enrollment(
            student=self.student,
            academic_year=self.year_2027,
            school_class=self.class_2027,
        )

        with self.assertRaises(ValidationError):
            duplicate.full_clean()


class EnrollmentAPITests(APITestCase):

    def setUp(self):
        self.year_2027 = AcademicYear.objects.create(
            year=2027,
            start_date="2027-01-15",
            end_date="2027-12-10",
        )

        self.year_2028 = AcademicYear.objects.create(
            year=2028,
            start_date="2028-01-15",
            end_date="2028-12-10",
        )

        self.grade = Grade.objects.create(
            name="Grade 10",
            level=10,
        )

        self.class_2027 = SchoolClass.objects.create(
            name="A",
            grade=self.grade,
            academic_year=self.year_2027,
        )

        self.class_2028 = SchoolClass.objects.create(
            name="A",
            grade=self.grade,
            academic_year=self.year_2028,
        )

        self.student = Student.objects.create(
            first_name="Test",
            surname="Learner",
        )

        User = get_user_model()

        self.staff_user = User.objects.create_user(
            username="staff",
            password="testpassword123",
            is_staff=True,
        )

        self.client.force_authenticate(user=self.staff_user)

        self.list_url = "/api/enrollments/"

    def test_staff_can_create_enrollment(self):
        response = self.client.post(
            self.list_url,
            {
                "student": str(self.student.id),
                "academic_year": str(self.year_2027.id),
                "school_class": str(self.class_2027.id),
            },
        )

        self.assertEqual(response.status_code, status.HTTP_201_CREATED)
        self.assertEqual(Enrollment.objects.count(), 1)

    def test_staff_can_list_enrollments(self):
        Enrollment.objects.create(
            student=self.student,
            academic_year=self.year_2027,
            school_class=self.class_2027,
        )

        response = self.client.get(self.list_url)

        self.assertEqual(response.status_code, status.HTTP_200_OK)
        self.assertEqual(len(response.data), 1)

    def test_staff_can_retrieve_enrollment(self):
        enrollment = Enrollment.objects.create(
            student=self.student,
            academic_year=self.year_2027,
            school_class=self.class_2027,
        )

        response = self.client.get(
            f"{self.list_url}{enrollment.id}/"
        )

        self.assertEqual(response.status_code, status.HTTP_200_OK)
        self.assertEqual(str(response.data["id"]), str(enrollment.id))

    def test_staff_can_update_enrollment_status(self):
        enrollment = Enrollment.objects.create(
            student=self.student,
            academic_year=self.year_2027,
            school_class=self.class_2027,
        )

        response = self.client.patch(
            f"{self.list_url}{enrollment.id}/",
            {"status": Enrollment.Status.COMPLETED},
        )

        self.assertEqual(response.status_code, status.HTTP_200_OK)

        enrollment.refresh_from_db()
        self.assertEqual(
            enrollment.status,
            Enrollment.Status.COMPLETED,
        )

    def test_api_rejects_mismatched_academic_year(self):
        response = self.client.post(
            self.list_url,
            {
                "student": str(self.student.id),
                "academic_year": str(self.year_2027.id),
                "school_class": str(self.class_2028.id),
            },
        )

        self.assertEqual(response.status_code, status.HTTP_400_BAD_REQUEST)
        self.assertEqual(Enrollment.objects.count(), 0)

    def test_api_rejects_duplicate_enrollment(self):
        Enrollment.objects.create(
            student=self.student,
            academic_year=self.year_2027,
            school_class=self.class_2027,
        )

        response = self.client.post(
            self.list_url,
            {
                "student": str(self.student.id),
                "academic_year": str(self.year_2027.id),
                "school_class": str(self.class_2027.id),
            },
        )

        self.assertEqual(response.status_code, status.HTTP_400_BAD_REQUEST)
        self.assertEqual(Enrollment.objects.count(), 1)

    def test_api_rejects_unauthenticated_requests(self):
        self.client.force_authenticate(user=None)

        response = self.client.get(self.list_url)

        self.assertEqual(response.status_code, status.HTTP_401_UNAUTHORIZED)
