from django.forms import ModelForm, DateTimeInput,HiddenInput
from django import forms
from django.contrib.auth.forms import AuthenticationForm,UserCreationForm
from django.contrib.auth import authenticate
from .models import Wine,Objednavka,Polozka,Comment,CustomUser
class CustomRegisterForm(UserCreationForm):
    """Form pro registraci – rozšířený o CustomUser pole."""
    email = forms.EmailField()
    first_name = forms.CharField()
    last_name = forms.CharField()
    class Meta:
        model = CustomUser
        fields = ['username', 'password1', 'password2', 'first_name', 'last_name', 'email', 'tel_number']
class LoginForm(AuthenticationForm):
    def clean(self):
        username = self.cleaned_data.get('username')
        password = self.cleaned_data.get('password')
        
        self.user_cache = authenticate(self.request,username = username,password = password)
        if self.user_cache is None:
            raise forms.ValidationError("Špatné uzvatelske jméno nebo heslo") 
class WineForm(ModelForm):
    class Meta:
        model = Wine
        fields = ['name','barva','rocnik','vyrPocet','Cena']

class ObjForm(ModelForm):
    class Meta:
        model = Objednavka
        exclude = ['celkova_cena','pocet_prodejitem']

class PolozkaForm(ModelForm):
    class Meta:
        model = Polozka
        fields = ['wine', 'mnozstvi']
        widgets = {
            'cena_polozky': HiddenInput(),  # Skryté pole pro cenu položky
        }

class CommentForm(ModelForm):
    class Meta:
        model = Comment
        fields = '__all__'
        