from rest_framework import generics

from academics.models import Enrollment
from academics.serializers import EnrollmentSerializer


class EnrollmentListCreateView(generics.ListCreateAPIView):
    queryset = Enrollment.objects.select_related(
        "student",
        "academic_year",
        "school_class",
    )
    serializer_class = EnrollmentSerializer


class EnrollmentDetailView(generics.RetrieveUpdateAPIView):
    queryset = Enrollment.objects.select_related(
        "student",
        "academic_year",
        "school_class",
    )
    serializer_class = EnrollmentSerializer
