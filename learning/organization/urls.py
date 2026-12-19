from django.urls import path
from .views import organization_view,organization_detail_view,instructor_view,instructor_detail_view,ListCreateOrganization


urlpatterns = [
    path('org/', organization_view, name='create_organization'),
    path('org/list/', ListCreateOrganization.as_view(), name='list_organization'),
    path('org/<int:id>/', organization_detail_view, name='organization_detail_view'),
    path('instructor/', instructor_view, name='create_instructor'),
    path('instructor/<int:id>/', instructor_detail_view, name='instructor_detail_view'),
]