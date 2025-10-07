from django.db import models
from django.contrib.auth.models import  AbstractUser
class CustomUser(AbstractUser):  # Dědí username, password (hashed), email, first_name, last_name atd.
    ROLE_CHOICES = (
        ('employee', 'Employee'),  # Zaměstnanec
        ('customer', 'Customer'),  # Zákazník
    )
    role = models.CharField(max_length=10, choices=ROLE_CHOICES, default='customer')
    name = models.CharField(max_length=30, blank=True)  # Místo first_name (nebo spoj s first_name)
    surname= models.CharField(max_length=30, blank=True)  # Místo last_name

    tel_number = models.IntegerField(blank=True, null=True)

    def __str__(self):
        return f"{self.first_name} {self.last_name} - {self.role}"

    # Metody pro role (užitečné v views)
    def is_employee(self):
        return self.role == 'employee'

    def is_customer(self):
        return self.role == 'customer'

    def save(self, *args, **kwargs):
        if self.name and self.surname:
            self.first_name = self.name
            self.last_name = self.surname
        super().save(*args, **kwargs)
        
        
class Wine(models.Model):
    name = models.CharField(max_length=50)
    barva = models.CharField(max_length=10)
    privlastek = models.CharField(max_length=20)
    rocnik = models.CharField(max_length=4)
    vyrPocet  = models.IntegerField()
    aktPocet = models.IntegerField()
    Cena = models.IntegerField()
    created = models.DateTimeField(auto_now_add= True)
    creator = models.ForeignKey(CustomUser,on_delete=models.SET_NULL, null=True)

    def __str__(self):
        return "{} {}".format(self.name,self.rocnik)
   
    def save(self,*args,**kwargs):
        if self.pk is None:
            self.aktPocet = self.vyrPocet 
        super().save(*args,**kwargs)
    
class Objednavka(models.Model):
    customer = models.ForeignKey(CustomUser, on_delete=models.SET_NULL, null=True)
    celkova_cena = models.IntegerField(default=0)
    pocet_prodejitem = models.IntegerField(default=0)
    zpracovana = models.BooleanField(default=False)
    casTrzby = models.DateTimeField(auto_now_add=True)

class Polozka(models.Model):
    prodej = models.ForeignKey(Objednavka, related_name='items', on_delete=models.CASCADE)
    wine = models.ForeignKey(Wine, on_delete=models.CASCADE)
    mnozstvi = models.IntegerField()
    
class Comment(models.Model):
    user = models.ForeignKey(CustomUser,on_delete=models.CASCADE)
    wine = models.ForeignKey(Wine,on_delete=models.CASCADE)
    body = models.TextField()
    update = models.DateTimeField(auto_now=True)
    created = models.DateTimeField(auto_now_add= True)

    def __str__(self):
        return self.body[0:50]

