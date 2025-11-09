from django.shortcuts import render, redirect
from .forms import RegisterForm  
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
    return render(request, 'users/profile.html')