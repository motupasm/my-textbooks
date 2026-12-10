from django.db import models
import uuid
from django.conf import settings

class AuditLog(models.Model):
    class Action(models.TextChoices):
        TEXTBOOK_ISSUED = "TEXTBOOK_ISSUED", "Textbook Issued"
        TEXTBOOK_RETURNED = "TEXTBOOK_RETURNED", "Textbook Returned"
        COPY_STATUS_CHANGED = "COPY_STATUS_CHANGED", "Copy Status Changed"
        RECORD_CORRECTED = "RECORD_CORRECTED", "Record Corrected"
        STUDENT_DEACTIVATED = "STUDENT_DEACTIVATED", "Student Deactivated"
        
    id = models.UUIDField(primary_key=True , default=uuid.uuid4,editable=False)
    actor = models.ForeignKey(settings.AUTH_USER_MODEL, on_delete=models.PROTECT , related_name="audit_logs")
    action = models.CharField(max_length=30,choices=Action.choices)
    description = models.TextField()
    entity_type = models.CharField(max_length=100)
    entity_id = models.CharField(max_length=100)
    metadata = models.JSONField(default=dict , blank=True)
    created_at = models.DateTimeField(auto_now_add=True) 
    
    class Meta:
        ordering = ["-created_at"]
        
    def __str__(self):
        return f"{self.action} - {self.actor}"

