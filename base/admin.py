from django.contrib import admin
from django.contrib.auth.admin import UserAdmin
from .models import Wine,Objednavka, CustomUser,Comment,Polozka
# Register your models here.

admin.site.register(CustomUser,UserAdmin)

admin.site.register(Wine)
admin.site.register(Objednavka)

admin.site.register(Comment)
admin.site.register(Polozka)