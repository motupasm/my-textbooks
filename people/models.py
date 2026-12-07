from django.db import models
import secrets
import string
import uuid
# Create your models here.
def generate_learner_reference():
    """Generate a random learner reference for Ntshuxeko High School."""

    random_number = "".join(
        secrets.choice("0123456789")
        for _ in range(5)
    )

    return f"NHS{random_number}"

class Student(models.Model):
    id = models.UUIDField(primary_key=True , default=uuid.uuid4 , editable=False)
    learner_reference = models.CharField(max_length=8,unique=True , default=generate_learner_reference)
    first_name = models.CharField(max_length=100)
    surname = models.CharField(max_length=100)
    is_active = models.BooleanField(default=True)
    created_at = models.DateTimeField(auto_now_add=True)
    updated_at = models.DateTimeField(auto_now=True)
    
    class Meta:
        ordering = ["first_name" , "surname"]
        
    def __str__(self):
        return f"{self.first_name} {self.surname} {self.learner_reference}"