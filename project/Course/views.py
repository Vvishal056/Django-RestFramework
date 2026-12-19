from rest_framework import viewsets, status
from rest_framework.response import Response

from .models import Course
from .serializers import CourseSerializer


class CourseViewSet(viewsets.ModelViewSet):

    serializer_class = CourseSerializer

    def get_queryset(self):
        return Course.objects.filter(is_deleted=False)

    def destroy(self, request, *args, **kwargs):
        course = self.get_object()
        course.is_deleted = True
        course.save()

        return Response(
            {"message": "Course soft deleted successfully"},
            status=status.HTTP_200_OK
        )