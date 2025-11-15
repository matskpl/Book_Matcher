from django.db import models
from django.contrib.auth.models import User
# Create your models here.
class Book(models.Model):
    GENRE_CHOICES = [
        ('fantasy', 'Fantasy'),
        ('sci_fi', 'Science Fiction'),
        ('kryminal', 'Kryminal'),
        ('romans', 'Romans'),
        ('thriller', 'Thriller'),
        ('biografia', 'Biografia'),
        ('historyczna', 'Historia'),
        ('liteteratura_faktu', 'Literatura faktu'),
        ('poezja', 'Poezja'),
        ('dramat', 'Dramat'),
        ('other', 'Inne'),
    ] 
    title = models.CharField(max_length=200, verbose_name="Tytuł")
    author = models.CharField(max_length=100, verbose_name="Autor")
    genre = models.CharField(max_length=25, choices=GENRE_CHOICES, verbose_name="Gatunek")
    publication_year = models.IntegerField(verbose_name="Rok wydania")
    description = models.TextField(verbose_name="Opis")
    cover_image = models.ImageField(upload_to='book_covers/', blank=True, null=True, verbose_name="Okładka")
    pages = models.IntegerField(verbose_name="Liczba stron",default=100)
    added_by = models.ForeignKey(User, on_delete=models.CASCADE, verbose_name="Dodane przez")
    created_at = models.DateTimeField(auto_now_add=True)
    updated_at = models.DateTimeField(auto_now=True)
    def __str__(self):
        return f"{self.title} - {self.author}"
