from django.contrib import admin
from .models import Customer, Order, Doctor, Patient

admin.site.register([Customer, Order, Doctor, Patient])