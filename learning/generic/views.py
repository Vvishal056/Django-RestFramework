from django.shortcuts import render
from .serializers import CustomerSerializer, CreateOrderSerializer, GetOrderSerializer, CreateDoctorSerializer, GetDoctorSerializer,PatientSerializer
from .models import Customer, Order, Doctor, Patient , Client
from rest_framework.generics import GenericAPIView 
from rest_framework.views import APIView
from rest_framework.response import Response 
from rest_framework.permissions import IsAuthenticated
# from rest_framework.generics import ListCreateAPIView , RetrieveUpdateDestroyAPIView # concreat -Generic
from .serializers import ClientSerializer
from rest_framework import viewsets
from .pagination import *


class  ClientList(APIView):
    serializer_class = ClientSerializer

    def get(self,request):
        client = Client.objects.order_by("id")
        paginator = Custom2Pagination()
        page = paginator.paginate_queryset(client,request,view=self)

        serializer = ClientSerializer(page , many=True)

        return paginator.get_paginated_response(serializer.data)

    def post(self, request):
        serializer = ClientSerializer(data=request.data)
        serializer.is_valid(raise_exception=True)
        if request.user.is_authenticated:
            serializer.save(created_by=request.user)
        else:
            serializer.save()
        return Response(serializer.data, status=201)

# ModelViewset
# class ClientViewSet(viewsets.ModelViewSet):
#     permission_classes = [IsAuthenticated]
#     queryset = Client.objects.all()
#     serializer_class = ClientSerializer
#     pagination_class = Custom2Pagination
#     # ordering  = ['-created_at-']


# concreat -Generic
# class CreateGetCilentView(ListCreateAPIView):
#     permission_classes = [IsAuthenticated]
#     queryset = Client.objects.all()
#     serializer_class = ClientSerializer

#     def perform_create(self, serializer):
#         serializer.save(created_by= self.request.user)


# class ClientDetailView(RetrieveUpdateDestroyAPIView):
#     lookup_field='id'
#     permission_classes = [IsAuthenticated]
#     queryset = Client.objects.all()
#     serializer_class = ClientSerializer


    def perform_create(self, serializer):
        serializer.save(created_by= self.request.user)


class CreateGetCustomerView(GenericAPIView):
    def get_serializer_class(self):
        if self.request.method == 'POST':
            return CustomerSerializer
        return CustomerSerializer

    def post(self, request):
        serializer = self.get_serializer(data=request.data)
        serializer.is_valid(raise_exception=True)
        serializer.save()
        return Response(serializer.data, status=201)

    def get(self, request):
        customers = Customer.objects.all()
        serializer = self.get_serializer(customers, many=True)
        return Response(serializer.data)


class CustomerDetailView(GenericAPIView):
    serializer_class = CustomerSerializer

    def get_object(self, id):
        return Customer.objects.filter(id=id).first()

    def get(self, request, id):
        customer = self.get_object(id)
        if not customer:
            return Response({'message': 'Customer not found'}, status=404)
        serializer = self.get_serializer(customer)
        return Response(serializer.data)

    def patch(self, request, id):
        customer = self.get_object(id)
        if not customer:
            return Response({'message': 'Customer not found'}, status=404)
        serializer = self.get_serializer(customer, data=request.data, partial=True)
        serializer.is_valid(raise_exception=True)
        serializer.save()
        return Response(serializer.data)

    def delete(self, request, id):
        customer = self.get_object(id)
        if not customer:
            return Response({'message': 'Customer not found'}, status=404)
        customer.delete()
        return Response({'message': 'Customer deleted successfully'}, status=204)
    



class CreateGetOrderView(GenericAPIView):
    def get_queryset(self):
        return Order.objects.filter(customer_id=4)
    def get_serializer_class(self):
        if self.request.method in ['POST','PATCH','PUT']:
            return CreateOrderSerializer
        return GetOrderSerializer
    def post(self, request):
        serializer = self.get_serializer(data=request.data)
        serializer.is_valid(raise_exception=True)
        serializer.save()
        return Response(serializer.data, status=201)

    def get(self, request):
        orders = self.get_queryset()
        serializer = self.get_serializer(orders, many=True)
        return Response(serializer.data)


class OrderDetailView(GenericAPIView):
    queryset = Order.objects.all()

    def get_object(self, id):
        return Order.objects.filter(id=id).first()
    def get_serializer_class(self):
        if self.request.method in ['PATCH','PUT']:
            return CreateOrderSerializer
        return GetOrderSerializer

    def get(self, request, id):
        order = self.get_object(id)
        if not order:
            return Response({'message': 'Order not found'}, status=404)
        serializer = self.get_serializer(order)
        return Response(serializer.data)

    def patch(self, request, id):
        order = self.get_object(id)
        if not order:
            return Response({'message': 'Order not found'}, status=404)
        serializer = CreateOrderSerializer(order, data=request.data, partial=True)
        serializer.is_valid(raise_exception=True)
        serializer.save()
        return Response(serializer.data)

    def delete(self, request, id):
        order = self.get_object(id)
        if not order:
            return Response({'message': 'Order not found'}, status=404)
        order.delete()
        return Response({'message': 'Order deleted successfully'}, status=204)


class CreateGetDoctorView(GenericAPIView):
    queryset = Doctor.objects.all()
    def get_serializer_class(self):
        if self.request.method in ['POST','PATCH','PUT']:
            return CreateDoctorSerializer
        return GetDoctorSerializer

    def post(self, request):
        serializer = self.get_serializer(data=request.data)
        serializer.is_valid(raise_exception=True)
        serializer.save()
        return Response(serializer.data, status=201)

    def get(self, request):
        doctors = Doctor.objects.all()
        serializer = self.get_serializer(doctors, many=True)
        return Response(serializer.data)


class CreateGetPatientView(GenericAPIView):
    permission_classes = [IsAuthenticated]
    def get_queryset(self):
        print(self.request.user)
        if self.request.user.role == 'doctor':
            return Patient.objects.filter(doctor__user=self.request.user)
        elif self.request.user.role == 'admin':
            return Patient.objects.all()
        return Patient.objects.none()
    serializer_class = PatientSerializer

    def post(self, request):
        serializer = self.get_serializer(data=request.data)
        serializer.is_valid(raise_exception=True)
        serializer.save()
        return Response(serializer.data, status=201)

    def get(self, request):
        patients = self.get_queryset()
        serializer = self.get_serializer(patients, many=True)
        return Response(serializer.data)