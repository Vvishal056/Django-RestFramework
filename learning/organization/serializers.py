from rest_framework import serializers
from drf_spectacular.utils import extend_schema_field
from .models import Organization,Instructor,Course




class InstructorSerializer(serializers.ModelSerializer):
    class Meta:
        model = Instructor
        fields = "__all__"
  
class OrganizationSerializer(serializers.ModelSerializer):
    instructors = serializers.SerializerMethodField()
    class Meta:
        model = Organization
        fields = ['id', 'name', 'description', 'created_at', 'updated_at', 'instructors']

    @extend_schema_field(InstructorSerializer(many=True))
    def get_instructors(self, obj):
        instructors = obj.instructors.all()
        return InstructorSerializer(instructors, many=True).data

