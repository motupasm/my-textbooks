from django.test import TestCase
from catalog.models import BookCopy, Subject
from academics.models import Grade
from catalog.services import create_book, create_book_copy
from django.contrib.auth import get_user_model
from rest_framework import status
from rest_framework.test import APITestCase

from catalog.models import Book, BookCopy, Subject


class CreateBookCopyTests(TestCase):

    def setUp(self):
        self.maths = Subject.objects.create(
            name="Mathematics",
            code="MTH"
        )

        self.grade_10 = Grade.objects.create(
            name="Grade 10",
            level=10
        )

    def test_first_copy_gets_number_001(self):
        book = create_book(
            title="Mathematics Textbook",
            subject=self.maths,
            grade=self.grade_10
        )

        copy = create_book_copy(book=book)

        self.assertEqual(copy.copy_number, 1)
        self.assertEqual(copy.copy_code, "MTH10-001-001")

    def test_next_copy_gets_next_number(self):
        book = create_book(
            title="Mathematics Textbook",
            subject=self.maths,
            grade=self.grade_10
        )

        create_book_copy(book=book)
        second_copy = create_book_copy(book=book)

        self.assertEqual(second_copy.copy_number, 2)
        self.assertEqual(second_copy.copy_code, "MTH10-001-002")

    def test_different_books_have_separate_copy_numbering(self):
        first_book = create_book(
            title="Mathematics Textbook",
            subject=self.maths,
            grade=self.grade_10
        )

        second_book = create_book(
            title="Mathematics Workbook",
            subject=self.maths,
            grade=self.grade_10
        )

        first_copy = create_book_copy(book=first_book)
        second_copy = create_book_copy(book=second_book)

        self.assertEqual(first_copy.copy_number, 1)
        self.assertEqual(second_copy.copy_number, 1)
        

class CatalogueAPITests(APITestCase):

    def setUp(self):
        self.maths = Subject.objects.create(
            name="Mathematics",
            code="MTH",
        )

        self.grade_10 = Grade.objects.create(
            name="Grade 10",
            level=10,
        )

        User = get_user_model()
        self.staff_user = User.objects.create_user(
            username="catalogue_staff",
            password="testpassword123",
            is_staff=True,
        )

        self.client.force_authenticate(user=self.staff_user)

        self.subject_url = "/api/catalog/subjects/"
        self.book_url = "/api/catalog/books/"
        self.copy_url = "/api/catalog/book-copies/"

    def test_staff_can_list_subjects(self):
        response = self.client.get(self.subject_url)

        self.assertEqual(response.status_code, status.HTTP_200_OK)
        self.assertEqual(len(response.data), 1)

    def test_staff_can_create_book(self):
        response = self.client.post(
            self.book_url,
            {
                "title": "Mathematics Textbook",
                "subject": self.maths.id,
                "grade": self.grade_10.id,
            },
        )

        self.assertEqual(response.status_code, status.HTTP_201_CREATED)

        book = Book.objects.get(title="Mathematics Textbook")

        self.assertEqual(book.book_number, 1)
        self.assertEqual(book.book_code, "MTH10-001")

    def test_book_identifiers_cannot_be_supplied_by_api(self):
        response = self.client.post(
            self.book_url,
            {
                "title": "Mathematics Workbook",
                "subject": self.maths.id,
                "grade": self.grade_10.id,
                "book_number": 99,
                "book_code": "FAKE-999",
            },
        )

        self.assertEqual(response.status_code, status.HTTP_201_CREATED)

        book = Book.objects.get(title="Mathematics Workbook")

        self.assertEqual(book.book_number, 1)
        self.assertEqual(book.book_code, "MTH10-001")

    def test_staff_can_retrieve_book(self):
        book = create_book(
            title="Mathematics Textbook",
            subject=self.maths,
            grade=self.grade_10,
        )

        response = self.client.get(
            f"{self.book_url}{book.id}/"
        )

        self.assertEqual(response.status_code, status.HTTP_200_OK)

    def test_staff_can_create_book_copy(self):
        book = create_book(
            title="Mathematics Textbook",
            subject=self.maths,
            grade=self.grade_10,
        )

        response = self.client.post(
            self.copy_url,
            {"book": str(book.id)},
        )

        self.assertEqual(response.status_code, status.HTTP_201_CREATED)

        copy = BookCopy.objects.get(book=book)

        self.assertEqual(copy.copy_number, 1)
        self.assertEqual(copy.copy_code, "MTH10-001-001")
        self.assertEqual(copy.status, BookCopy.Status.AVAILABLE)

    def test_copy_identifiers_and_status_cannot_be_supplied(self):
        book = create_book(
            title="Mathematics Textbook",
            subject=self.maths,
            grade=self.grade_10,
        )

        response = self.client.post(
            self.copy_url,
            {
                "book": str(book.id),
                "copy_number": 99,
                "copy_code": "FAKE-999",
                "status": BookCopy.Status.LOST,
            },
        )

        self.assertEqual(response.status_code, status.HTTP_201_CREATED)

        copy = BookCopy.objects.get(book=book)

        self.assertEqual(copy.copy_number, 1)
        self.assertEqual(copy.copy_code, "MTH10-001-001")
        self.assertEqual(copy.status, BookCopy.Status.AVAILABLE)

    def test_staff_can_retrieve_book_copy(self):
        book = create_book(
            title="Mathematics Textbook",
            subject=self.maths,
            grade=self.grade_10,
        )

        copy = create_book_copy(book=book)

        response = self.client.get(
            f"{self.copy_url}{copy.id}/"
        )

        self.assertEqual(response.status_code, status.HTTP_200_OK)

    def test_unauthenticated_requests_are_rejected(self):
        self.client.force_authenticate(user=None)

        response = self.client.get(self.book_url)

        self.assertEqual(
            response.status_code,
            status.HTTP_401_UNAUTHORIZED,
        )

