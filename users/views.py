from django.shortcuts import render, redirect
from .forms import RegisterForm, ProfileForm
from .models import Profile
from books.models import Book
from django.contrib.auth import login
from django.contrib.auth.decorators import login_required

def register(request):
    if request.method == 'POST':
        form = RegisterForm(request.POST)
        
        if form.is_valid():
            user = form.save()     
            login(request, user)   
            
            return redirect('profile') 
    
    
    else:
        form = RegisterForm()
    
    return render(request, 'users/register.html', {'form': form})
@login_required
def profile(request):
    profile, created = Profile.objects.get_or_create(user=request.user)
    if request.method == 'POST':
        form = ProfileForm(request.POST, instance=profile)
        if form.is_valid():
            form.save()
            return redirect('profile')
    else:
        form = ProfileForm(instance=profile)
    user_books_query = Book.objects.filter(added_by=request.user)

    author_filter = request.GET.get('author', '')
    year_filter = request.GET.get('publication_year', '')
    genre_filter = request.GET.get('genre', '')

    sort_by = request.GET.get('sort_by', 'date_desc') 

    if author_filter:
        user_books_query = user_books_query.filter(author__icontains=author_filter)
        
    if year_filter:
        try:
            user_books_query = user_books_query.filter(publication_year=int(year_filter))
        except (ValueError, TypeError):
            pass 

    if genre_filter:
        user_books_query = user_books_query.filter(genre=genre_filter)

    if sort_by == 'title_asc':
        user_books_query = user_books_query.order_by('title')
    elif sort_by == 'year_desc':
        user_books_query = user_books_query.order_by('-publication_year')
    else:
        user_books_query = user_books_query.order_by('-created_at')
    books_count = user_books_query.count()
    current_filters = {
        'author': author_filter,
        'publication_year': year_filter,
        'genre': genre_filter
    }
    context = {
        'form': form,
        'user_books': user_books_query,
        'books_count': books_count,
        'genre_choices': Book.GENRE_CHOICES,
        'filters': current_filters, 
        'current_sort': sort_by
    }
    return render(request, 'users/profile.html', context)
@login_required
def user_books(request):
    user_books = Book.objects.filter(added_by=request.user)
    books_count = user_books.count()
    return render(request, 'users/user_books.html', {
        'user_books': user_books,
        'books_count': books_count
    })