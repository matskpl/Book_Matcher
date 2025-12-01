from django.contrib.auth.forms import UserCreationForm
from django.contrib.auth.models import User
from users.models import Profile, ChatMessage
from django import forms

class RegisterForm(UserCreationForm):
    class Meta:
        model = User
        fields = ['username', 'email', 'first_name', 'last_name']
    def clean_email(self):
        email = self.cleaned_data.get('email')
        if User.objects.filter(email=email).exists():
            raise forms.ValidationError("Konto z tym adresem email już istnieje.")
        return email

class ProfileForm(forms.ModelForm):
    class Meta:
        model = Profile
        fields = ['bio']
        
        widgets = {
            'bio': forms.Textarea(attrs={
                'class': 'form-input', 
                'rows': 5,
                'placeholder': 'Napisz coś o sobie i swoich książkowych preferencjach...',
            })
        }