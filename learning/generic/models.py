from django.db import models
from base.models import BaseModel
from django.contrib.auth import get_user_model

User = get_user_model()

# Create your models here

class Customer(BaseModel):
    name = models.CharField(max_length=100)
    email = models.EmailField()
    phone = models.CharField(max_length=20, blank=True, null=True)


    def __str__(self):
        return self.name



class Order(BaseModel):
    customer = models.ForeignKey(Customer, on_delete=models.CASCADE, related_name='orders')
    order_date = models.DateTimeField(auto_now_add=True)
    total_amount = models.DecimalField(max_digits=10, decimal_places=2)


    def __str__(self):
        return f"Order {self.id} - {self.customer.name}"
    



class Doctor(BaseModel):
    user = models.OneToOneField(User, on_delete=models.CASCADE, related_name='doctor_profile',null=True,blank=True)
    name = models.CharField(max_length=100)
    specialization = models.CharField(max_length=100)
    email = models.EmailField()
    phone = models.CharField(max_length=20, blank=True, null=True)


    def __str__(self):
        return self.name



class Patient(BaseModel):
    name = models.CharField(max_length=100)
    age = models.IntegerField()
    gender = models.CharField(max_length=10)
    email = models.EmailField()
    phone = models.CharField(max_length=20, blank=True, null=True)
    doctor = models.ForeignKey(Doctor, on_delete=models.SET_NULL, null=True, related_name='patients')


    def __str__(self):
        return self.name



class Client(BaseModel):
    name = models.CharField(max_length=100)
    address = models.CharField(max_length=100)
    email = models.EmailField(null= True)
    phone = models.CharField(max_length=20,blank=True,null=True)
    created_by = models.ForeignKey(User,on_delete=models.SET_NULL,null=True,related_name='client_created')

    def __str__(self):
        return self.name

