from django.db import models
from people.models import Student
from django.core.exceptions import ValidationError


class AcademicYear(models.Model):
    year = models.PositiveSmallIntegerField(unique=True)
    start_date = models.DateField()
    end_date = models.DateField()
    is_active = models.BooleanField(default=False)
    
    created_at = models.DateTimeField(auto_now_add=True)
    updated_at = models.DateTimeField(auto_now=True)
    
    class Meta:
        ordering = ["-year"]
        
    def __str__(self):
        return str(self.year)
    
    
class Grade(models.Model):
    name = models.CharField(max_length=20 , unique=True)
    level = models.PositiveSmallIntegerField(unique=True)
    
    def __str__(self):
        return self.name
    
    class Meta:
        ordering = ["level"]
        
        
class SchoolClass(models.Model):
    name = models.CharField(max_length=20)

    grade = models.ForeignKey(
        Grade,
        on_delete=models.PROTECT,
        related_name="classes"
    )

    academic_year = models.ForeignKey(
        AcademicYear,
        on_delete=models.PROTECT,
        related_name="classes"
    )

    def __str__(self):
        return f"{self.grade.name} {self.name} ({self.academic_year.year})"

    class Meta:
        ordering = ["grade__level", "name"]
        constraints = [
            models.UniqueConstraint(
                fields=["name", "grade", "academic_year"],
                name="unique_class_per_grade_year"
            )
        ]
        
class Enrollment(models.Model):
    class Status(models.TextChoices):
        ACTIVE = "ACTIVE", "Active"
        COMPLETED = "COMPLETED", "Completed"
        TRANSFERRED = "TRANSFERRED", "Transferred"
        WITHDRAWN = "WITHDRAWN", "Withdrawn"

    student = models.ForeignKey(
        Student,
        on_delete=models.PROTECT,
        related_name="enrollments"
    )

    academic_year = models.ForeignKey(
        AcademicYear,
        on_delete=models.PROTECT,
        related_name="enrollments"
    )

    school_class = models.ForeignKey(
        SchoolClass,
        on_delete=models.PROTECT,
        related_name="enrollments"
    )

    status = models.CharField(
        max_length=20,
        choices=Status.choices,
        default=Status.ACTIVE
    )

    enrolled_at = models.DateTimeField(auto_now_add=True)

    class Meta:
        ordering = ["student__surname", "student__first_name"]
        constraints = [
            models.UniqueConstraint(
                fields=["student", "academic_year"],
                name="unique_student_enrollment_per_year"
            )
        ]

    def __str__(self):
        return (
            f"{self.student.learner_reference} - "
            f"{self.academic_year.year} - "
            f"{self.school_class}"
        )
        
    def clean(self):
        super().clean()
        
        if self.academic_year_id and  self.school_class_id:
            if self.academic_year_id != self.school_class.academic_year_id:
                raise ValidationError({
                    "school_class":(
                        "The selected class does not belong "
                        "to the selected academic year."
                    )
                })
