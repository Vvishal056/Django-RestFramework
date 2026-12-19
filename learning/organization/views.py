from django.shortcuts import render
from rest_framework.decorators import api_view
from django.http import JsonResponse
from drf_spectacular.utils import extend_schema, OpenApiTypes
from .models import Organization,Instructor
from .serializers import OrganizationSerializer,InstructorSerializer





@extend_schema(
    methods=['POST'],
    request=OrganizationSerializer,
    responses={201: OrganizationSerializer},
)
@extend_schema(
    methods=['GET'],
    responses={200: OrganizationSerializer(many=True)},
)
@api_view(['POST','GET'])
def organization_view(request):
    # get all attributes of request object 
    print(request.__dict__)
    if request.method == 'POST':
       serializer = OrganizationSerializer(data=request.data)
       serializer.is_valid(raise_exception=True)
       serializer.save()
       return JsonResponse(serializer.data, status=201)
    elif request.method == 'GET':
        organizations = Organization.objects.all()
        serializer = OrganizationSerializer(organizations, many=True)
        return JsonResponse(serializer.data, safe=False)


@extend_schema(
    methods=['PATCH'],
    request=OrganizationSerializer,
    responses={200: OpenApiTypes.OBJECT, 404: OpenApiTypes.OBJECT},
)
@extend_schema(
    methods=['DELETE'],
    responses={200: OpenApiTypes.OBJECT, 404: OpenApiTypes.OBJECT},
)
@extend_schema(
    methods=['GET'],
    responses={200: OrganizationSerializer, 404: OpenApiTypes.OBJECT},
)
@api_view(['PATCH', 'DELETE','GET'])
def organization_detail_view(request, id):
    organization = Organization.objects.filter(id=id).first()

    if not organization:
        return JsonResponse({'message': 'Organization not found'}, status=404)

    if request.method == 'PATCH':
        name = request.data.get('name')
        description = request.data.get('description')
        if name:
            organization.name = name
        if description:
            organization.description = description
        organization.save()
        return JsonResponse({'message': 'Organization updated successfully'})

    elif request.method == 'DELETE':
        organization.delete()
        return JsonResponse({'message': 'Organization deleted successfully'})

    else:
        data = {'id': organization.id, 'name': organization.name, 'description': organization.description}
        return JsonResponse(data)

@extend_schema(
    methods=['POST'],
    request=InstructorSerializer,
    responses={201: InstructorSerializer},
)
@extend_schema(
    methods=['GET'],
    responses={200: InstructorSerializer(many=True)},
)
@api_view(['POST','GET'])
def instructor_view(request):
    if request.method == 'POST':
        serializer = InstructorSerializer(data=request.data)
        serializer.is_valid(raise_exception=True)
        serializer.save()
        return JsonResponse(serializer.data, status=201)
    elif request.method == 'GET':
        instructors = Instructor.objects.all()
        serializer = InstructorSerializer(instructors, many=True)
        return JsonResponse(serializer.data, safe=False)


@extend_schema(
    methods=['PATCH'],
    request=InstructorSerializer,
    responses={200: OpenApiTypes.OBJECT, 404: OpenApiTypes.OBJECT},
)
@extend_schema(
    methods=['DELETE'],
    responses={200: OpenApiTypes.OBJECT, 404: OpenApiTypes.OBJECT},
)
@extend_schema(
    methods=['GET'],
    responses={200: InstructorSerializer, 404: OpenApiTypes.OBJECT},
)
@api_view(['PATCH', 'DELETE','GET'])
def instructor_detail_view(request, id):
    instructor = Instructor.objects.filter(id=id).first()

    if not instructor:
        return JsonResponse({'message': 'Instructor not found'}, status=404)

    if request.method == 'PATCH':
        name = request.data.get('name')
        email = request.data.get('email')
        organization_id = request.data.get('organization')

        if name:
            instructor.name = name
        if email:
            instructor.email = email
        if organization_id:
            organization = Organization.objects.filter(id=organization_id).first()
            if organization:
                instructor.organization = organization
            else:
                return JsonResponse({'message': 'Organization not found'}, status=404)

        instructor.save()
        return JsonResponse({'message': 'Instructor updated successfully'})

    elif request.method == 'DELETE':
        instructor.delete()
        return JsonResponse({'message': 'Instructor deleted successfully'})

    else:
        data = {
            'id': instructor.id,
            'name': instructor.name,
            'email': instructor.email,
            'organization': instructor.organization.id if instructor.organization else None
        }
        return JsonResponse(data)


from rest_framework.views import APIView
from rest_framework.permissions import IsAuthenticated,AllowAny
from rest_framework import permissions

class ListCreateOrganization(APIView):
    serializer_class = OrganizationSerializer

    def get_permissions(self):
        if self.request.method in permissions.SAFE_METHODS:
            return [AllowAny()]
        return [IsAuthenticated()]

    @extend_schema(responses={200: OrganizationSerializer(many=True)})
    def get(self, request):
        organizations = Organization.objects.all()
        serializer = OrganizationSerializer(organizations, many=True)
        return JsonResponse(serializer.data, safe=False)

    @extend_schema(request=OrganizationSerializer, responses={201: OrganizationSerializer})
    def post(self, request):
        serializer = OrganizationSerializer(data=request.data)
        serializer.is_valid(raise_exception=True)
        serializer.save()
        return JsonResponse(serializer.data, status=201)