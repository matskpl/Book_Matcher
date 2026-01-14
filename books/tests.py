from django.test import TestCase, Client
from django.urls import reverse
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

class BookIntegrationTest(TestCase):
    def setUp(self):
        self.user = User.objects.create_user(username='testuser2', password='password123')
        self.client = Client()

    def test_user_can_add_book_and_see_it_on_list(self):
        self.client.login(username='testuser2', password='password123')
        
        add_book_url = reverse('add_book')
        book_data = {
            'title': 'Testowa Integracja',
            'author': 'Jan Kowalski',
            'genre': 'kryminal',
            'publication_year': 2024,
            'description': 'Opis testowy.',
            'pages': 250
        }
        
        response = self.client.post(add_book_url, book_data)
        
        self.assertRedirects(response, reverse('profile'))
        
        self.assertEqual(Book.objects.count(), 1)
        self.assertEqual(Book.objects.first().title, 'Testowa Integracja')