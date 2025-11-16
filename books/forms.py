from django import forms
from .models import Book
from datetime import datetime
class BookForm(forms.ModelForm):
    class Meta:
        model = Book
        fields = ['title', 'author', 'genre', 'publication_year', 'description', 'cover_image', 'pages']
        widgets = {
            'title': forms.TextInput(attrs={'class': 'form-control'}),
            'author': forms.TextInput(attrs={'class': 'form-control'}),
            'genre': forms.Select(attrs={'class': 'form-control'}),
            'publication_year': forms.NumberInput(attrs={'class': 'form-control'}),
            'description': forms.Textarea(attrs={'class': 'form-control', 'rows': 4}),
            'cover_image': forms.FileInput(attrs={'class': 'form-control'}),
            'pages': forms.NumberInput(attrs={'class': 'form-control'}),
        }
    def clean_publication_year(self):
        year = self.cleaned_data.get('publication_year')
        current_year = datetime.now().year
        if (year < 0 or year > current_year):
            raise forms.ValidationError(f"Rok wydania musi być między 0 a {current_year}.")
        return year
    def clean_pages(self):
        pages = self.cleaned_data.get('pages')
        if pages <= 0:
            raise forms.ValidationError("Liczba stron musi być większa od 0.")
        return pages

    def clean_title(self):
        title = self.cleaned_data.get('title')
        if not title.strip():
            raise forms.ValidationError("Tytuł jest wymagany.")
        return title.strip()

    def clean_author(self):
        author = self.cleaned_data.get('author')
        if not author.strip():
            raise forms.ValidationError("Autor jest wymagany.")
        return author.strip()