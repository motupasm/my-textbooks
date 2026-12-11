
from rest_framework import serializers

from circulation.models import Borrowing
from django.utils import timezone


class OverdueBorrowingSerializer(serializers.ModelSerializer):
    learner_reference = serializers.CharField(
        source="enrollment.student.learner_reference",
        read_only=True,
    )

    learner_name = serializers.SerializerMethodField()

    school_class = serializers.CharField(
        source="enrollment.school_class",
        read_only=True,
    )

    book_title = serializers.CharField(
        source="book_copy.book.title",
        read_only=True,
    )

    copy_code = serializers.CharField(
        source="book_copy.copy_code",
        read_only=True,
    )

    days_overdue = serializers.SerializerMethodField()

    class Meta:
        model = Borrowing
        fields = [
            "id",
            "learner_reference",
            "learner_name",
            "school_class",
            "book_title",
            "copy_code",
            "issued_at",
            "due_date",
            "days_overdue",
        ]

    def get_learner_name(self, obj) -> str:
        student = obj.enrollment.student
        return f"{student.first_name} {student.surname}"

    def get_days_overdue(self, obj) -> int:
        return (timezone.localdate() - obj.due_date).days



class OutstandingBorrowingSerializer(serializers.ModelSerializer):
    learner_reference = serializers.CharField(
        source="enrollment.student.learner_reference",
        read_only=True,
    )

    learner_name = serializers.SerializerMethodField()

    school_class = serializers.CharField(
        source="enrollment.school_class",
        read_only=True,
    )

    book_title = serializers.CharField(
        source="book_copy.book.title",
        read_only=True,
    )

    copy_code = serializers.CharField(
        source="book_copy.copy_code",
        read_only=True,
    )

    is_overdue = serializers.BooleanField(read_only=True)

    class Meta:
        model = Borrowing
        fields = [
            "id",
            "learner_reference",
            "learner_name",
            "school_class",
            "book_title",
            "copy_code",
            "issued_at",
            "due_date",
            "is_overdue",
        ]

    def get_learner_name(self, obj) -> str:
        student = obj.enrollment.student
        return f"{student.first_name} {student.surname}"

class CirculationSummarySerializer(serializers.Serializer):
    start_date = serializers.DateField()
    end_date = serializers.DateField()
    total_issued = serializers.IntegerField()
    total_returned = serializers.IntegerField()

class CirculationSummaryQuerySerializer(serializers.Serializer):
    start_date = serializers.DateField()
    end_date = serializers.DateField()

    def validate(self, attrs):
        if attrs["start_date"] > attrs["end_date"]:
            raise serializers.ValidationError(
                "Start date cannot be later than end date."
            )

        return attrs

class InventoryStatusSerializer(serializers.Serializer):
    status = serializers.CharField()
    total = serializers.IntegerField()


class InventorySummarySerializer(serializers.Serializer):
    total_copies = serializers.IntegerField()
    by_status = InventoryStatusSerializer(many=True)