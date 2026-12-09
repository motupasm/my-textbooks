from django.test import TestCase
from catalog.models import BookCopy, Subject
from academics.models import Grade
from catalog.services import create_book, create_book_copy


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
