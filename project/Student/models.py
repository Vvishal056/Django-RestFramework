
from django.db import models
from Department.models import Department
from Course.models import Course


class Student(models.Model):

    name = models.CharField(max_length=100)

    age = models.PositiveIntegerField()

    email = models.EmailField(unique=True)

    department = models.ForeignKey(
        Department,
        on_delete=models.PROTECT,
        related_name="students"
    )

    courses = models.ManyToManyField(
        Course,
        related_name="students",
        blank=True
    )

    is_deleted = models.BooleanField(default=False)

    created_at = models.DateTimeField(auto_now_add=True)
    updated_at = models.DateTimeField(auto_now=True)

    def __str__(self):
        return self.name
 