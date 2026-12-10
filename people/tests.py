from django.contrib.auth import get_user_model
from rest_framework.test import APITestCase
from rest_framework.authtoken.models import Token
from rest_framework import status
from audit.models import AuditLog

from people.models import Student

User = get_user_model()


class StudentRegistrationTests(APITestCase):

    def setUp(self):
        self.staff = User.objects.create_user(
            username="staff1",
            password="testpassword123",
            is_staff=True
        )

        self.token = Token.objects.create(user=self.staff)

        self.client.credentials(
            HTTP_AUTHORIZATION=f"Token {self.token.key}"
        )

        self.url = "/api/students/"

    def test_staff_can_register_student(self):
        response = self.client.post(
            self.url,
            {
                "first_name": "John",
                "surname": "Doe"
            },
            format="json"
        )

        self.assertEqual(response.status_code, status.HTTP_201_CREATED)
        self.assertEqual(Student.objects.count(), 1)

    def test_learner_reference_is_generated_automatically(self):
        response = self.client.post(
            self.url,
            {
                "first_name": "Jane",
                "surname": "Doe"
            },
            format="json"
        )

        self.assertEqual(response.status_code, status.HTTP_201_CREATED)

        student = Student.objects.get(
            first_name="Jane"
        )

        self.assertRegex(
            student.learner_reference,
            r"^NHS\d{6}$"
        )

    def test_staff_cannot_choose_learner_reference(self):
        response = self.client.post(
            self.url,
            {
                "first_name": "Peter",
                "surname": "Smith",
                "learner_reference": "NHS123456"
            },
            format="json"
        )

        self.assertEqual(response.status_code, status.HTTP_201_CREATED)

        student = Student.objects.get(first_name="Peter")

        self.assertNotEqual(
            student.learner_reference,
            "NHS123456"
        )

    def test_unauthenticated_user_cannot_register_student(self):
        self.client.credentials()

        response = self.client.post(
            self.url,
            {
                "first_name": "John",
                "surname": "Doe"
            },
            format="json"
        )

        self.assertEqual(
            response.status_code,
            status.HTTP_401_UNAUTHORIZED
        )

        self.assertEqual(Student.objects.count(), 0)

    def test_staff_can_retrieve_student_list(self):
        Student.objects.create(
            first_name="John",
            surname="Doe"
        )

        response = self.client.get(self.url)

        self.assertEqual(response.status_code, status.HTTP_200_OK)
        self.assertEqual(len(response.data), 1)
        
    def test_staff_can_retrieve_individual_student(self):
        student = Student.objects.create(
            first_name="John",
            surname="Doe"
        )

        response = self.client.get(
            f"{self.url}{student.pk}/"
        )

        self.assertEqual(response.status_code, status.HTTP_200_OK)
        self.assertEqual(response.data["first_name"], "John")
    
    def test_staff_can_update_student_details(self):
        student = Student.objects.create(
            first_name="John",
            surname="Doe"
        )

        response = self.client.patch(
            f"{self.url}{student.pk}/",
            {"first_name": "Jonathan"},
            format="json"
        )

        self.assertEqual(response.status_code, status.HTTP_200_OK)

        student.refresh_from_db()

        self.assertEqual(student.first_name, "Jonathan")
        
    def test_staff_cannot_change_learner_reference(self):
        student = Student.objects.create(
            first_name="John",
            surname="Doe"
        )

        original_reference = student.learner_reference

        response = self.client.patch(
            f"{self.url}{student.pk}/",
            {"learner_reference": "NHS123456"},
            format="json"
        )

        self.assertEqual(response.status_code, status.HTTP_200_OK)

        student.refresh_from_db()

        self.assertEqual(
            student.learner_reference,
            original_reference
        )
        
    def test_staff_can_deactivate_student(self):
        student = Student.objects.create(
            first_name="John",
            surname="Doe"
        )

        response = self.client.post(
            f"{self.url}{student.pk}/deactivate/"
        )

        self.assertEqual(response.status_code, status.HTTP_200_OK)

        student.refresh_from_db()
        self.assertFalse(student.is_active)

        self.assertTrue(
            AuditLog.objects.filter(
                actor=self.staff,
                action=AuditLog.Action.STUDENT_DEACTIVATED,
                entity_id=str(student.pk)
            ).exists()
        )
        
    def test_already_inactive_student_cannot_be_deactivated_again(self):
        student = Student.objects.create(
            first_name="John",
            surname="Doe",
            is_active=False
        )

        response = self.client.post(
            f"{self.url}{student.pk}/deactivate/"
        )

        self.assertEqual(
            response.status_code,
            status.HTTP_400_BAD_REQUEST
        )

        self.assertFalse(
            AuditLog.objects.filter(
                entity_id=str(student.pk),
                action=AuditLog.Action.STUDENT_DEACTIVATED
            ).exists()
        )
        
    def test_unauthenticated_user_cannot_deactivate_student(self):
        student = Student.objects.create(
            first_name="John",
            surname="Doe"
        )

        self.client.credentials()

        response = self.client.post(
            f"{self.url}{student.pk}/deactivate/"
        )

        self.assertEqual(
            response.status_code,
            status.HTTP_401_UNAUTHORIZED
        )

        student.refresh_from_db()
        self.assertTrue(student.is_active)