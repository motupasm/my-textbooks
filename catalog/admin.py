from django.contrib import admin
from .models import Subject , Book

@admin.register(Subject)
class SubjectAdmin(admin.ModelAdmin):
    list_display = ("name" , "code" , "created_at")
    search_fields = ("name" , "code")
    ordering = (["name"])


@admin.register(Book)
class BookAdmin(admin.ModelAdmin):
    list_display = ("title" , "isbn" , "edition" , "publisher" , "subject" , "grade" , "created_at" , "updated_at")
    search_fields = ("title" , "isbn" ,"subject" , "grade")
    ordering = (["title"])