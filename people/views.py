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
from people.serializers import StudentLookupSerializer

from django.utils import timezone
from datetime import timedelta

from rest_framework.throttling import AnonRateThrottle
from rest_framework.permissions import AllowAny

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
        

class StudentLookupThrottle(AnonRateThrottle):
    scope = "student_lookup"
class StudentLookupView(APIView):
    
    permission_classes = [AllowAny]
    throttle_classes = [StudentLookupThrottle]

    @extend_schema(
        request=OpenApiTypes.OBJECT,
        responses={200: StudentLookupSerializer},
    )
    def post(self, request, learner_reference):
        pin = request.data.get("pin")

        if not isinstance(pin, str) or len(pin) != 4 or not pin.isdigit():
            return Response(
                {"detail": "A valid 4-digit PIN is required."},
                status=status.HTTP_400_BAD_REQUEST,
            )

        student = get_object_or_404(
            Student,
            learner_reference=learner_reference,
            is_active=True,
        )

        now = timezone.now()
        if student.pin_locked_until and student.pin_locked_until <= now:
            student.failed_pin_attempts = 0
            student.pin_locked_until = None
            student.save(update_fields=[
                "failed_pin_attempts",
                "pin_locked_until",
            ])

        if student.pin_locked_until and student.pin_locked_until > now:
            return Response(
                {"detail": "Too many incorrect attempts. Try again later."},
                status=status.HTTP_429_TOO_MANY_REQUESTS,
            )

        if not student.pin or not student.verify_pin(pin):
            student.failed_pin_attempts += 1

            if student.failed_pin_attempts >= 5:
                student.pin_locked_until = now + timedelta(minutes=15)

            student.save(update_fields=[
                "failed_pin_attempts",
                "pin_locked_until",
            ])

            return Response(
                {"detail": "Invalid learner reference or PIN."},
                status=status.HTTP_403_FORBIDDEN,
            )

        student.failed_pin_attempts = 0
        student.pin_locked_until = None
        student.save(update_fields=[
            "failed_pin_attempts",
            "pin_locked_until",
        ])

        serializer = StudentLookupSerializer(student)

        return Response(serializer.data, status=status.HTTP_200_OK)
