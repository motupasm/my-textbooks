
from django.urls import path
from people.views import (
    StudentListCreateView,
    StudentDetailView,
    StudentDeactivateView,
    StudentLookupView,
)

urlpatterns = [
    path("", StudentListCreateView.as_view(), name="student-list-create"),
    path(
        "lookup/<str:learner_reference>/",
        StudentLookupView.as_view(),
        name="student-lookup",
    ),
    path("<uuid:pk>/", StudentDetailView.as_view(), name="student-detail"),
    path(
        "<uuid:pk>/deactivate/",
        StudentDeactivateView.as_view(),
        name="student-deactivate",
    ),
]
