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
    return render(request, 'users/profile.html', {'form': form})
@login_required
def user_books(request):
    user_books = Book.objects.filter(added_by=request.user)
    books_count = user_books.count()
    return render(request, 'users/user_books.html', {
        'user_books': user_books,
        'books_count': books_count
    })