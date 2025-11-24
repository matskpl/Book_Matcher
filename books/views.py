from django.shortcuts import render, redirect, get_object_or_404
from django.contrib.auth.decorators import login_required
from .models import Book
from .forms import BookForm
from django.contrib import messages
# Create your views here.
@login_required
def add_book(request):
    if request.method == 'POST':
        form = BookForm(request.POST, request.FILES)
        if form.is_valid():
            book = form.save(commit=False)
            book.added_by = request.user
            title = book.title.strip()
            author = book.author.strip()
            existing_book = Book.objects.filter(
                title__iexact=title,
                author__iexact=author,
                added_by=request.user
            ).first()
            
            if existing_book:
                form.add_error(None, f'Już dodałeś książkę "{title}" autorstwa {author} do swojej biblioteki.')
                return render(request, 'books/add_book.html', {'form': form})
            book.save()
            messages.success(request, f'Książka "{book.title}" została dodana!')
            return redirect('profile')
    else:
        form = BookForm()
    return render(request, 'books/add_book.html', {'form': form})

@login_required
def user_books(request):
    user_books = Book.objects.filter(added_by=request.user)
    books_count = user_books.count()  
    return render(request, 'users/user_books.html', {  
        'user_books': user_books,  
        'books_count': books_count
    })
@login_required
def delete_book(request, book_id):
    book = get_object_or_404(Book, id=book_id, added_by=request.user)
    book_title = book.title
    book.delete()
    messages.success(request, f'Książka "{book_title}" została usunięta!')
    return redirect('user_books')