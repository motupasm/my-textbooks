from django.db import models
from academics.models import Grade
import uuid
from django.core.validators import RegexValidator


class Subject(models.Model):
    name = models.CharField(max_length=100,unique=True)
    code = models.CharField(max_length=3,unique=True , validators=[
        RegexValidator(
            regex=r"^[A-Z]{3}$",
            message="SUbject code must contain exactly three uppercase letters."
        )
    ])
    
    created_at = models.DateTimeField(auto_now_add=True)
    updated_at = models.DateTimeField(auto_now=True)
    class Meta:
        ordering = ["name"]
        
    def __str__(self):
        return f"{self.name} ({self.code})"



class Book(models.Model):
    title = models.CharField(max_length=255)

    isbn = models.CharField(
        max_length=13,
        unique=True,
        null=True,
        blank=True
    )
    book_number = models.PositiveIntegerField(editable=False , null=True , blank=True)
    book_code = models.CharField(max_length=20 , unique=True , editable=False , null=True , blank=True)
    edition = models.CharField(max_length=50, blank=True)

    publisher = models.CharField(max_length=150, blank=True)

    subject = models.ForeignKey(
        Subject,
        on_delete=models.PROTECT,
        related_name="books"
    )

    grade = models.ForeignKey(
        Grade,
        on_delete=models.PROTECT,
        related_name="books"
    )

    created_at = models.DateTimeField(auto_now_add=True)
    updated_at = models.DateTimeField(auto_now=True)

    class Meta:
        ordering = ["title", "grade__level"]
        indexes = [
            models.Index(fields=["title"]),
            models.Index(fields=["isbn"]),
        ]
        constraints = [
            models.UniqueConstraint(
                fields=["subject", "grade", "book_number"],
                name="unique_book_number_per_subject_grade"
    )
]

    def __str__(self):
        return f"{self.title} - {self.grade.name}"


class BookCopy(models.Model):
    class Status(models.TextChoices):
        AVAILABLE = "AVAILABLE", "Available"
        BORROWED = "BORROWED", "Borrowed"
        DAMAGED = "DAMAGED", "Damaged"
        LOST = "LOST", "Lost"
        RETIRED = "RETIRED", "Retired"
        
    id = models.UUIDField(primary_key=True , default=uuid.uuid4,editable=False)
    book = models.ForeignKey(Book , on_delete=models.PROTECT,related_name="copies")
    copy_code = models.CharField(max_length=20 , unique=True,editable=False)
    copy_number = models.PositiveIntegerField(null=True , blank=True)
    status = models.CharField(max_length=20 , choices=Status.choices , default=Status.AVAILABLE)
    acquired_at = models.DateField(null=True ,blank=True)
    created_at = models.DateTimeField(auto_now_add=True)
    updated_at = models.DateTimeField(auto_now=True)
    
    class Meta:
        ordering = ["book__title" , "copy_code"]
        constraints = [
            models.UniqueConstraint(
                fields=["book", "copy_number"],
                name="unique_copy_number_per_book"
    )
]
        
    def __str__(self):
        return f"{self.book.title} - {self.copy_code}"