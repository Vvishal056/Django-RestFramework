from django.shortcuts import render
from django.http import HttpResponse,JsonResponse
from rest_framework.decorators import api_view
from django.contrib.auth import authenticate, login as auth_login
from rest_framework.decorators import authentication_classes, permission_classes
from rest_framework.permissions import AllowAny
from rest_framework.views import APIView
from rest_framework.response import Response
from rest_framework import serializers
from rest_framework_simplejwt.exceptions import TokenError
from rest_framework_simplejwt.tokens import RefreshToken
from drf_spectacular.utils import extend_schema, inline_serializer, OpenApiTypes
from .serializers import LoginSerializer, RegisterSerializer
# Create your views here.
@extend_schema(responses={200: OpenApiTypes.OBJECT})
@api_view(['GET'])
def first_view(request):
    return JsonResponse({"message": "Hello World"})


@extend_schema(responses={200: OpenApiTypes.OBJECT})
@api_view(['GET'])
def second_view(request, id=None):
    return JsonResponse({"message": "Hello World from second view"})



LoginResponseSerializer = inline_serializer(
    name="LoginResponse",
    fields={
        "message": serializers.CharField(),
        "access_token": serializers.CharField(),
        "refresh_token": serializers.CharField(),
    },
)

RegisterResponseSerializer = inline_serializer(
    name="RegisterResponse",
    fields={
        "message": serializers.CharField(),
        "user": RegisterSerializer(),
    },
)


@extend_schema(
    request=LoginSerializer,
    responses={200: LoginResponseSerializer, 401: OpenApiTypes.OBJECT},
)
class LoginView(APIView):
    permission_classes = [AllowAny]  # Allow any user to access this view

    def post(self, request):
        username = request.data.get('username')
        password = request.data.get('password')

        user = authenticate(request, username=username, password=password)
        if user is not None:
            # Generate JWT token
            refresh = RefreshToken.for_user(user)
            access_token = str(refresh.access_token)

            return Response({
                "message": "Login successful",
                "access_token": access_token,
                "refresh_token": str(refresh),
            })
            
        else:
            return Response({"message": "Invalid credentials"}, status=401)


RefreshRequestSerializer = inline_serializer(
    name="RefreshRequest",
    fields={"refresh_token": serializers.CharField()},
)

RefreshResponseSerializer = inline_serializer(
    name="RefreshResponse",
    fields={
        "message": serializers.CharField(),
        "access_token": serializers.CharField(),
        "refresh_token": serializers.CharField(),
    },
)


@extend_schema(
    request=RefreshRequestSerializer,
    responses={200: RefreshResponseSerializer, 400: OpenApiTypes.OBJECT, 401: OpenApiTypes.OBJECT},
)
class RefreshView(APIView):
    permission_classes = [AllowAny]
    authentication_classes = []

    def post(self, request):
        raw_token = request.data.get("refresh_token") or request.data.get("refresh")
        if not raw_token:
            return Response({"message": "refresh_token is required."}, status=400)

        try:
            refresh = RefreshToken(raw_token)
        except TokenError:
            return Response({"message": "Refresh token is invalid or expired."}, status=401)

        return Response({
            "message": "Token refreshed",
            "access_token": str(refresh.access_token),
            "refresh_token": str(refresh),
        })


@extend_schema(
    request=RegisterSerializer,
    responses={201: RegisterResponseSerializer, 400: OpenApiTypes.OBJECT},
)
class RegisterView(APIView):
    permission_classes = [AllowAny]
    authentication_classes = []

    def post(self, request):
        serializer = RegisterSerializer(data=request.data)
        serializer.is_valid(raise_exception=True)
        serializer.save()

        return Response({
            "message": "Registration successful",
            "user": serializer.data,
        }, status=201)