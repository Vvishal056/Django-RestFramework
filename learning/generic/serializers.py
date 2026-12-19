from .models import Customer,Order,Doctor,Patient
from rest_framework import serializers
from django.contrib.auth import get_user_model
from .models import Client
from django.db import transaction

User = get_user_model()

class ClientSerializer(serializers.ModelSerializer):
    class Meta:
        model = Client
        fields = '__all__'

class CustomerSerializer(serializers.ModelSerializer):
    class Meta:
        model = Customer
        fields = '__all__'



class CreateOrderSerializer(serializers.ModelSerializer):
    class Meta:
        model = Order
        fields = '__all__'


class GetOrderSerializer(serializers.ModelSerializer):
    customer = CustomerSerializer(read_only=True)

    class Meta:
        model = Order
        fields = '__all__'




class CreateDoctorSerializer(serializers.ModelSerializer):
    class Meta:
        model = Doctor
        fields = '__all__'


    def validate(self, data):
        return data


    def create(self, validated_data):
        # transaction.atomic() #start a transction->either all or noncd
        user = User.objects.create_user(
            username=validated_data['name'],
            email=validated_data['email'],
            role = 'doctor',
            password=validated_data.get('password','defaultpassword') # You can set a default password or handle it differently
        )
        doctor = Doctor.objects.create(user=user, **validated_data)
        return doctor
    

class GetDoctorSerializer(serializers.ModelSerializer):
    user = serializers.StringRelatedField(read_only=True)

    class Meta:
        model = Doctor
        fields = '__all__'

class PatientSerializer(serializers.ModelSerializer):
    class Meta:
        model = Patient
        fields = '__all__'
