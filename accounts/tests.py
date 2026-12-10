
from django.contrib.auth import get_user_model
from rest_framework.test import APITestCase
from rest_framework.authtoken.models import Token
from rest_framework import status

User = get_user_model()


class StaffLoginTests(APITestCase):

    def setUp(self):
        self.staff = User.objects.create_user(
            username="staff1",
            password="testpassword123",
            is_staff=True
        )

        self.url = "/api/auth/login/"

    def test_staff_can_login(self):
        response = self.client.post(
            self.url,
            {
                "username": "staff1",
                "password": "testpassword123"
            },
            format="json"
        )

        self.assertEqual(response.status_code, status.HTTP_200_OK)
        self.assertIn("token", response.data)
        self.assertEqual(response.data["username"], "staff1")

        self.assertTrue(
            Token.objects.filter(user=self.staff).exists()
        )

    def test_invalid_password_is_rejected(self):
        response = self.client.post(
            self.url,
            {
                "username": "staff1",
                "password": "wrongpassword"
            },
            format="json"
        )

        self.assertEqual(
            response.status_code,
            status.HTTP_400_BAD_REQUEST
        )

    def test_non_staff_user_cannot_login(self):
        User.objects.create_user(
            username="ordinary",
            password="testpassword123",
            is_staff=False
        )

        response = self.client.post(
            self.url,
            {
                "username": "ordinary",
                "password": "testpassword123"
            },
            format="json"
        )

        self.assertEqual(
            response.status_code,
            status.HTTP_400_BAD_REQUEST
        )

    def test_inactive_staff_cannot_login(self):
        self.staff.is_active = False
        self.staff.save()

        response = self.client.post(
            self.url,
            {
                "username": "staff1",
                "password": "testpassword123"
            },
            format="json"
        )

        self.assertEqual(
            response.status_code,
            status.HTTP_400_BAD_REQUEST
        )
        
    
    def test_api_rejects_request_without_token(self):
        response = self.client.get("/api/auth/protected-test/")

        self.assertEqual(response.status_code, status.HTTP_401_UNAUTHORIZED)
        
    def test_protected_endpoint_rejects_unauthenticated_request(self):
        response = self.client.get("/api/auth/protected-test/")

        self.assertEqual(response.status_code, status.HTTP_401_UNAUTHORIZED)


    def test_protected_endpoint_accepts_valid_token(self):
        token = Token.objects.create(user=self.staff)

        self.client.credentials(
            HTTP_AUTHORIZATION=f"Token {token.key}"
        )

        response = self.client.get("/api/auth/protected-test/")

        self.assertEqual(response.status_code, status.HTTP_200_OK)
        self.assertEqual(response.data["username"], "staff1")


    def test_protected_endpoint_rejects_invalid_token(self):
        self.client.credentials(
            HTTP_AUTHORIZATION="Token invalid-token"
        )

        response = self.client.get("/api/auth/protected-test/")

        self.assertEqual(response.status_code, status.HTTP_401_UNAUTHORIZED)
        
    def test_staff_can_logout(self):
        token = Token.objects.create(user=self.staff)

        self.client.credentials(
            HTTP_AUTHORIZATION=f"Token {token.key}"
        )

        response = self.client.post("/api/auth/logout/")

        self.assertEqual(response.status_code, status.HTTP_200_OK)
        self.assertFalse(Token.objects.filter(user=self.staff).exists())
    def test_deleted_token_cannot_access_protected_endpoint(self):
        token = Token.objects.create(user=self.staff)

        self.client.credentials(
            HTTP_AUTHORIZATION=f"Token {token.key}"
        )

        self.client.post("/api/auth/logout/")

        response = self.client.get("/api/auth/protected-test/")

        self.assertEqual(
            response.status_code,
            status.HTTP_401_UNAUTHORIZED
        ) 
