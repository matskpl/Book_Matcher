from django.test import TestCase
from django.contrib.auth.models import User
from .models import Book

class BookModelTest(TestCase):
    def setUp(self):
        self.user = User.objects.create_user(username='testuser', password='password123')

    def test_book_creation(self):
        book = Book.objects.create(
            title="Wiedźmin",
            author="Andrzej Sapkowski",
            genre="fantasy",
            publication_year=1993,
            description="Super książka",
            added_by=self.user,
            pages=300
        )
        
        self.assertEqual(book.title, "Wiedźmin")
        self.assertEqual(book.pages, 300)
        self.assertEqual(str(book), "Wiedźmin - Andrzej Sapkowski")
        self.assertEqual(Book.objects.count(), 1)