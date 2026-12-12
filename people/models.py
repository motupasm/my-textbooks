from django.db import models
import secrets
import string
import uuid
from django.contrib.auth.hashers import make_password, check_password


def generate_learner_reference():
    random_number = "".join(
        secrets.choice("0123456789")
        for _ in range(6)
    )

    return f"NHS{random_number}"
class Student(models.Model):
    id = models.UUIDField(primary_key=True , default=uuid.uuid4 , editable=False)
    learner_reference = models.CharField(max_length=9,unique=True , default=generate_learner_reference)
    first_name = models.CharField(max_length=100)
    surname = models.CharField(max_length=100)
    is_active = models.BooleanField(default=True)
    created_at = models.DateTimeField(auto_now_add=True)
    updated_at = models.DateTimeField(auto_now=True)
    pin = models.CharField(max_length=128, blank=True)
    failed_pin_attempts = models.PositiveSmallIntegerField(default=0)
    pin_locked_until = models.DateTimeField(null=True, blank=True)
    
    def set_pin(self, raw_pin):
        self.pin = make_password(raw_pin)

    def verify_pin(self, raw_pin):
        return check_password(raw_pin, self.pin)
    
    class Meta:
        ordering = ["first_name" , "surname"]
        
    def __str__(self):
        return f"{self.first_name} {self.surname} {self.learner_reference}"