
from django.test import TestCase
from django.core.exceptions import ValidationError

from people.models import Student
from .models import AcademicYear, Grade, SchoolClass, Enrollment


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
