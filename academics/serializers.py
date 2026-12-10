
from rest_framework import serializers

from academics.models import Enrollment


class EnrollmentSerializer(serializers.ModelSerializer):
    class Meta:
        model = Enrollment
        fields = [
            "id",
            "student",
            "academic_year",
            "school_class",
            "status",
            "enrolled_at",
        ]
        read_only_fields = ["id", "enrolled_at"]

    def validate(self, attrs):
        academic_year = attrs.get(
            "academic_year",
            getattr(self.instance, "academic_year", None)
        )
        school_class = attrs.get(
            "school_class",
            getattr(self.instance, "school_class", None)
        )

        if (
            academic_year
            and school_class
            and school_class.academic_year_id != academic_year.id
        ):
            raise serializers.ValidationError(
                "The selected class does not belong to the selected academic year."
            )
            
        student = attrs.get(
    "student",
    getattr(self.instance, "student", None)
    )

        if student and academic_year:
            duplicate = Enrollment.objects.filter(
                student=student,
                academic_year=academic_year,
            )

            if self.instance:
                duplicate = duplicate.exclude(pk=self.instance.pk)

            if duplicate.exists():
                raise serializers.ValidationError(
                    "This learner is already enrolled in this academic year."
                )

        return attrs
