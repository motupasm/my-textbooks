from rest_framework import generics
from people.models import Student
from people.serializers import StudentSerializer

from rest_framework.views import APIView
from rest_framework.response import Response
from rest_framework import status
from django.shortcuts import get_object_or_404

from audit.models import AuditLog

from django.db import transaction
from drf_spectacular.utils import extend_schema
from drf_spectacular.types import OpenApiTypes

class StudentListCreateView(generics.ListCreateAPIView):
    queryset = Student.objects.all()
    serializer_class = StudentSerializer

class StudentDetailView(generics.RetrieveUpdateAPIView):
    queryset = Student.objects.all()
    serializer_class = StudentSerializer
    

class StudentDeactivateView(APIView):
    
    @extend_schema(
    request=None,
    responses={200: OpenApiTypes.OBJECT},
)
    @transaction.atomic
    def post(self, request , pk):
        student = get_object_or_404(
            Student ,
            pk=pk
        )
        
        if not student.is_active:
            return Response({"message" : "This learner is already inactive."}, status=status.HTTP_400_BAD_REQUEST)
            
        student.is_active = False
        student.save(update_fields=["is_active" , "updated_at"])
        
        AuditLog.objects.create(
            actor = request.user,
            action = AuditLog.Action.STUDENT_DEACTIVATED,
            description = "A learner was deactivated.",
            entity_type = "Student",
            entity_id=str(student.pk),
            metadata={
                "learner_reference": student.learner_reference,
                "reason":"Learner deactivated"
            }   
        )
        
        return Response(
            {"message":"Learner successfully deactivated."},
            status=status.HTTP_200_OK
        )
        
    