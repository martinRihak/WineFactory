from django.shortcuts import render, redirect
from django.contrib.auth import authenticate, login, logout
from django.contrib.auth.decorators import login_required
from django.contrib import messages
from django.db.models import F
from django.core.exceptions import ValidationError
from django.urls import reverse
from .models import Wine, Objednavka, CustomUser, Comment, Polozka
from .forms import (
    WineForm, ObjForm, PolozkaForm, CommentForm, LoginForm, CustomRegisterForm
)  

# ====================== Test ===============================
# ====================== Autentizace ======================

def login_view(request):
    """Přihlašovací view s autentizací a přesměrováním."""
    if request.user.is_authenticated:
        return redirect('home')

    if request.method == 'POST':
        form = LoginForm(request, data=request.POST)
        if form.is_valid():
            user = form.get_user()
            if user is not None:
                login(request, user)
                messages.success(request, f'Vítej, {user.username}!')
                next_url = request.POST.get('next', 'home')
                return redirect(next_url)
            else:
                messages.error(request, 'Interní chyba při autentizaci.')
        else:
            messages.error(request, 'Špatné údaje – zkuste znovu.')
    else:
        form = LoginForm()

    return render(request, 'base/login.html', {'form': form})

def logout_view(request):
    """Odhlášení s přesměrováním na login."""
    logout(request)
    messages.success(request, 'Úspěšně jsi se odhlásil.')
    return redirect('login')

def register_view(request):
    """Registrace nového uživatele (default role: customer)."""
    if request.user.is_authenticated:
        return redirect('home')  # Už přihlášený nemůže registrovat

    if request.method == 'POST':
        form = CustomRegisterForm(request.POST)
        if form.is_valid():
            user = form.save(commit=False)
            user.role = 'customer'  # Default role pro zákazníky
            user.save()
            login(request, user)  # Auto-přihlášení po registraci
            messages.success(request, f'Účet vytvořen! Vítej, {user.username}.')
            return redirect('home')
    else:
        form = CustomRegisterForm()

    return render(request, 'base/register.html', {'form': form})

# ====================== Základní stránky ======================

@login_required(login_url='login')
def home(request):
    """Domovská stránka – pouze pro přihlášené."""
    context = {'name': request.user.username}
    return render(request, 'base/home.html', context)

def infoOdrudy(request):
    """Informační stránka o odrůdách – dostupná všem."""
    return render(request, 'base/infoOdrudy.html')

def creator(request):
    """Stránka o tvůrci – dostupná všem."""
    context = {}
    return render(request, 'base/creator.html', context)

# ====================== Správa vín ======================

@login_required(login_url='login')
def wine(request):
    """Seznam vín – pouze pro přihlášené (např. employee)."""
    wines = Wine.objects.all()
    return render(request, 'base/wine.html', {'wines': wines})

@login_required(login_url='login')
def add_wine(request):
    """Přidání nového vína."""
    form = WineForm()
    if request.method == 'POST':
        form = WineForm(request.POST)
        if form.is_valid():
            wine = form.save(commit=False)
            wine.creator = request.user  # Přiřadit tvůrce (employee)
            wine.save()
            return redirect('wine')
    context = {'form': form}
    return render(request, 'base/add_wine.html', context)

@login_required(login_url='login')
def edit_wine(request, pk):
    """Editace vína."""
    wine = Wine.objects.get(id=pk)
    form = WineForm(instance=wine)
    if request.method == 'POST':
        form = WineForm(request.POST, instance=wine)
        if form.is_valid():
            form.save()
            return redirect('wine')
    context = {'form': form}
    return render(request, 'base/add_wine.html', context)

@login_required(login_url='login')
def delete_wine(request, pk):
    """Smazání vína."""
    wine = Wine.objects.get(id=pk)
    if request.method == 'POST':
        wine.delete()
        return redirect('wine')
    return render(request, 'base/delete.html', {'obj': wine})

# ====================== Objednávky a prodej ======================

@login_required(login_url='login')
def objednavka(request):
    """Seznam objednávek."""
    obj = Objednavka.objects.all()
    context = {'obj': obj}
    return render(request, 'base/objednavka.html', context)

@login_required(login_url='login')
def add_objednavka(request):
    """Přidání nové objednávky."""
    form = ObjForm()
    if request.method == 'POST':
        form = ObjForm(request.POST)
        if form.is_valid():
            objednavka = form.save(commit=False)
            objednavka.customer = request.user  # Přiřadit zákazníka
            objednavka.save()
            return redirect(reverse('pridat_polozku', kwargs={'objednavka_id': objednavka.id}))
    context = {'form': form}
    return render(request, 'base/add_obj.html', context)

@login_required(login_url='login')
def pridatPolozku(request, objednavka_id):
    """Přidání položky k objednávce."""
    objednavka = Objednavka.objects.get(id=objednavka_id)
    form = PolozkaForm()
    if request.method == 'POST':
        form = PolozkaForm(request.POST)
        if form.is_valid():
            polozka = form.save(commit=False)
            polozka.prodej = objednavka

            # Kontrola skladu
            if polozka.wine.aktPocet < polozka.mnozstvi:
                raise ValidationError("Nedostatečný počet vín na skladu.")

            # Aktualizace objednávky
            objednavka.pocet_prodejitem = objednavka.items.count() + 1
            objednavka.celkova_cena = F('celkova_cena') + (polozka.wine.Cena * polozka.mnozstvi)
            objednavka.save()

            # Aktualizace vína
            polozka.wine.aktPocet = F('aktPocet') - polozka.mnozstvi
            polozka.wine.save()  # Uložit změny v modelu Wine
            polozka.save()

            return redirect(reverse('pridat_polozku', kwargs={'objednavka_id': objednavka_id}))
    context = {'polo': form, 'objednavka': objednavka}
    return render(request, 'base/pridat_polozku.html', context)

@login_required(login_url='login')
def moreWines(request, wine_id):
    """Detail vína."""
    wine = Wine.objects.get(id=wine_id)
    context = {'wine': wine}
    return render(request, 'base/chyby/moreWines.html', context)

@login_required(login_url='login')
def update_objednavky(request):
    """Aktualizace stavu objednávek."""
    if request.method == 'POST':
        objednavky = Objednavka.objects.all()
        for objednavka in objednavky:
            checkbox_name = f'zpracovana_{objednavka.id}'
            objednavka.zpracovana = checkbox_name in request.POST
            objednavka.save()
    return redirect('objednavka')

@login_required(login_url='login')
def viewObjednavka(request, objednavka_id):
    """Detail objednávky."""
    objednavka = Objednavka.objects.get(id=objednavka_id)
    context = {'objednavka': objednavka}
    return render(request, 'base/view_objednavka.html', context)

# ====================== Zákazníci a komentáře ======================

@login_required(login_url='login')
def customer(request):
    """Seznam zákazníků – pouze pro employee."""
    customers = CustomUser.objects.filter(role='customer')
    context = {'customers': customers}
    return render(request, 'base/customer.html', context)

@login_required(login_url='login')
def comment(request, wine_id):
    """Komentáře k vínu."""
    wine = Wine.objects.get(id=wine_id)
    comments = Comment.objects.filter(wine=wine)
    context = {'wine': wine, 'comments': comments}
    return render(request, 'base/comments.html', context)

@login_required(login_url='login')
def add_comment(request, wine_id):
    """Přidání komentáře."""
    wine = Wine.objects.get(id=wine_id)
    form = CommentForm()
    if request.method == 'POST':
        form = CommentForm(request.POST)
        if form.is_valid():
            comment = form.save(commit=False)
            comment.user = request.user  # Přiřadit autora (customer)
            comment.wine = wine
            comment.save()
            return redirect('comments', wine_id=wine_id)
    context = {'form': form, 'wine': wine}
    return render(request, 'base/add_comment.html', context)