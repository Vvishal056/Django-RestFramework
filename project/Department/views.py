from rest_framework import viewsets
from rest_framework.response import Response
from rest_framework import status

from .models import Department
from .serializers import DepartmentSerializer


class DepartmentViewSet(viewsets.ModelViewSet):

    serializer_class = DepartmentSerializer

    def get_queryset(self):
        return Department.objects.filter(is_deleted=False)

    def destroy(self, request, *args, **kwargs):
        department = self.get_object()
        department.is_deleted = True
        department.save()

        return Response(
            {"message": "Department soft deleted successfully"},
            status=status.HTTP_200_OK
        )