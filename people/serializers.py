from rest_framework import serializers
from people.models import Student
from circulation.models import Borrowing


class StudentSerializer(serializers.ModelSerializer):
    class Meta:
        model = Student
        fields = [
            "id",
            "learner_reference",
            "first_name",
            "surname",
            "is_active",
            "created_at",
            "updated_at",
        ]
        read_only_fields = [
            "id",
            "learner_reference",
            "is_active",
            "created_at",
            "updated_at",
        ]
        
class BorrowedBookLookupSerializer(serializers.ModelSerializer):
    book_title = serializers.CharField(source="book_copy.book.title")
    copy_code = serializers.CharField(source="book_copy.copy_code")
    is_overdue = serializers.BooleanField(read_only=True)

    class Meta:
        model = Borrowing
        fields = [
            "book_title",
            "copy_code",
            "issued_at",
            "due_date",
            "is_overdue",
        ]


class StudentLookupSerializer(serializers.ModelSerializer):
    borrowed_books = serializers.SerializerMethodField()

    class Meta:
        model = Student
        fields = [
            "learner_reference",
            "first_name",
            "surname",
            "is_active",
            "borrowed_books",
        ]

    def get_borrowed_books(self, student):
        borrowings = Borrowing.objects.filter(
            enrollment__student=student,
            closed_at__isnull=True,
            enrollment__status="ACTIVE",
        ).select_related(
            "book_copy__book",
            "enrollment",
        )

        return BorrowedBookLookupSerializer(
            borrowings,
            many=True,
        ).data
