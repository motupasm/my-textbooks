from django.urls import path
from people.views import StudentListCreateView,StudentDetailView,StudentDeactivateView

urlpatterns = [
    path("", StudentListCreateView.as_view(), name="student-list-create"),
    path("<uuid:pk>/", StudentDetailView.as_view(), name="student-detail"),
    path("<uuid:pk>/deactivate/", StudentDeactivateView.as_view(), name="student-deactivate"
),
]