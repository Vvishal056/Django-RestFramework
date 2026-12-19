from rest_framework import viewsets, status
from rest_framework.response import Response
from rest_framework.decorators import action
from django.db.models import Avg

from .models import Student
from .serializers import StudentSerializer


class StudentViewSet(viewsets.ModelViewSet):

    serializer_class = StudentSerializer

    def get_queryset(self):
        return Student.objects.filter(is_deleted=False)

    # 3. Students older than 20
    @action(detail=False, methods=['get'])
    def older_than_20(self, request):
        students = self.get_queryset().filter(age__gt=20)
        serializer = self.get_serializer(students, many=True)
        return Response(serializer.data)

    # 4. Students whose names contain "ra"
    @action(detail=False, methods=['get'])
    def search_by_name(self, request):
        students = self.get_queryset().filter(name__icontains='ra')
        serializer = self.get_serializer(students, many=True)
        return Response(serializer.data)

    # 5. Students in IT department
    @action(detail=False, methods=['get'])
    def it_students(self, request):
        students = self.get_queryset().filter(
            department__name__iexact='IT'
        )
        serializer = self.get_serializer(students, many=True)
        return Response(serializer.data)

    # 6. Count students in each department
    @action(detail=False, methods=['get'])
    def department_counts(self, request):
        from Department.models import Department

        departments = Department.objects.filter(is_deleted=False)

        data = []
        for department in departments:
            count = self.get_queryset().filter(
                department=department
            ).count()

            data.append({
                'department': department.name,
                'student_count': count
            })

        return Response(data)

    # 7. Courses of one student
    @action(detail=True, methods=['get'])
    def courses(self, request, pk=None):
        student = self.get_object()
        courses = student.courses.filter(is_deleted=False)

        from Course.serializers import CourseSerializer
        serializer = CourseSerializer(courses, many=True)

        return Response(serializer.data)

    # 8. Average student age
    @action(detail=False, methods=['get'])
    def average_age(self, request):
        average = self.get_queryset().aggregate(
            average_age=Avg('age')
        )

        return Response(average)

    # 9. Sort students by age, oldest first
    @action(detail=False, methods=['get'])
    def oldest_first(self, request):
        students = self.get_queryset().order_by('-age')
        serializer = self.get_serializer(students, many=True)
        return Response(serializer.data)

    # 10. Students with department details
    @action(detail=False, methods=['get'])
    def with_department(self, request):
        students = self.get_queryset().select_related('department')
        serializer = self.get_serializer(students, many=True)
        return Response(serializer.data)

    # Soft delete
    def destroy(self, request, *args, **kwargs):
        student = self.get_object()
        student.is_deleted = True
        student.save()

        return Response(
            {"message": "Student soft deleted successfully"},
            status=status.HTTP_200_OK
        )