
from rest_framework import serializers

from catalog.models import Subject, Book, BookCopy


class SubjectSerializer(serializers.ModelSerializer):
    class Meta:
        model = Subject
        fields = [
            "id",
            "name",
            "code",
            "created_at",
            "updated_at",
        ]
        read_only_fields = ["id", "created_at", "updated_at"]


class BookSerializer(serializers.ModelSerializer):
    class Meta:
        model = Book
        fields = [
            "id",
            "title",
            "isbn",
            "edition",
            "publisher",
            "subject",
            "grade",
            "book_number",
            "book_code",
            "created_at",
            "updated_at",
        ]
        read_only_fields = [
            "id",
            "book_number",
            "book_code",
            "created_at",
            "updated_at",
        ]

    def create(self, validated_data):
        from catalog.services import create_book

        return create_book(**validated_data)


class BookCopySerializer(serializers.ModelSerializer):
    class Meta:
        model = BookCopy
        fields = [
            "id",
            "book",
            "copy_code",
            "copy_number",
            "status",
            "acquired_at",
            "created_at",
            "updated_at",
        ]
        read_only_fields = [
            "id",
            "copy_code",
            "copy_number",
            "status",
            "created_at",
            "updated_at",
        ]

    def create(self, validated_data):
        from catalog.services import create_book_copy

        return create_book_copy(**validated_data)
