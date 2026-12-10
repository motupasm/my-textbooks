from rest_framework import serializers
from people.models import Student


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