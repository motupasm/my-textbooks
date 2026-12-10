
from django.urls import path

from catalog.views import (
    SubjectListView,
    BookListCreateView,
    BookDetailView,
    BookCopyListCreateView,
    BookCopyDetailView,
)

urlpatterns = [
    path("subjects/", SubjectListView.as_view(), name="subject-list"),

    path("books/", BookListCreateView.as_view(), name="book-list-create"),
    path("books/<int:pk>/", BookDetailView.as_view(), name="book-detail"),

    path(
        "book-copies/",
        BookCopyListCreateView.as_view(),
        name="book-copy-list-create",
    ),
    path(
        "book-copies/<uuid:pk>/",
        BookCopyDetailView.as_view(),
        name="book-copy-detail",
    ),
]
