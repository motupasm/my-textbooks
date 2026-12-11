from rest_framework import serializers

from academics.models import Enrollment
from catalog.models import BookCopy
from circulation.models import ConditionAssessment


class IssueTextbookSerializer(serializers.Serializer):
    enrollment = serializers.PrimaryKeyRelatedField(
        queryset=Enrollment.objects.all()
    )

    book_copy = serializers.PrimaryKeyRelatedField(
        queryset=BookCopy.objects.all()
    )

    due_date = serializers.DateField()

    condition = serializers.ChoiceField(
        choices=ConditionAssessment.Condition.choices
    )

    notes = serializers.CharField(
        required=False,
        allow_blank=True
    )


class ReturnTextbookSerializer(serializers.Serializer):
    book_copy = serializers.PrimaryKeyRelatedField(
        queryset=BookCopy.objects.all()
    )

    condition = serializers.ChoiceField(
        choices=ConditionAssessment.Condition.choices
    )

    notes = serializers.CharField(
        required=False,
        allow_blank=True
    )