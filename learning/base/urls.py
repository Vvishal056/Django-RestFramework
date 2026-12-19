from django.urls import path
from .views import CreateGetRecordView, RecordDetailView

urlpatterns = [
    path('records/', CreateGetRecordView.as_view(), name='create_get_record'),
    path('records/<int:pk>/', RecordDetailView.as_view(), name='record_detail')
]