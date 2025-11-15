from django.contrib import admin
from .models import Book

@admin.register(Book)
class BookAdmin(admin.ModelAdmin):
    list_display = ['title', 'author', 'genre', 'publication_year', 'added_by', 'created_at']
    list_filter = ['genre', 'publication_year', 'created_at']
    search_fields = ['title', 'author']
    readonly_fields = ['created_at', 'updated_at']
