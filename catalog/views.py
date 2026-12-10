
from rest_framework import generics

from catalog.models import Subject, Book, BookCopy
from catalog.serializers import (
    SubjectSerializer,
    BookSerializer,
    BookCopySerializer,
)


class SubjectListView(generics.ListAPIView):
    queryset = Subject.objects.all()
    serializer_class = SubjectSerializer


class BookListCreateView(generics.ListCreateAPIView):
    queryset = Book.objects.select_related(
        "subject",
        "grade",
    )
    serializer_class = BookSerializer


class BookDetailView(generics.RetrieveAPIView):
    queryset = Book.objects.select_related(
        "subject",
        "grade",
    )
    serializer_class = BookSerializer


class BookCopyListCreateView(generics.ListCreateAPIView):
    queryset = BookCopy.objects.select_related(
        "book",
        "book__subject",
        "book__grade",
    )
    serializer_class = BookCopySerializer


class BookCopyDetailView(generics.RetrieveAPIView):
    queryset = BookCopy.objects.select_related(
        "book",
        "book__subject",
        "book__grade",
    )
    serializer_class = BookCopySerializer
