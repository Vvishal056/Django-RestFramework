from django.shortcuts import render
from rest_framework.views import APIView
from rest_framework.response import Response
from .models import Record
from .serializers import RecordSerializer


class CreateGetRecordView(APIView):
    serializer_class = RecordSerializer
    authentication_classes = []  # Disable authentication for this view
    parser_classes = []  # Disable parsing for this view
    permission_classes = []  # Disable permission checks for this view
    http_method_names = ['get']  # Allow only GET and POST methods
    def post(self, request):
        # Create a new record
        data = request.data
        serializer = RecordSerializer(data=data)
        if not serializer.is_valid():
            return Response({'error': 'Invalid data', 'details': serializer.errors}, status=400)        
        serializer.save()
        return Response({'message': 'Record created successfully', 'record_id': serializer.instance.id})
    def get(self, request):
        # Get all records
        records = Record.objects.all()
        serializer = RecordSerializer(records, many=True)
        return Response(serializer.data)


class RecordDetailView(APIView):
    serializer_class = RecordSerializer

    def get(self, request, pk):
        # Get a specific record by ID
        try:
            record = Record.objects.get(pk=pk)
        except Record.DoesNotExist:
            return Response({'error': 'Record not found'}, status=404)
        serializer = RecordSerializer(record)
        return Response(serializer.data)


    def patch(self, request, pk):
        # Update a specific record by ID
        try:
            record = Record.objects.get(pk=pk)
        except Record.DoesNotExist:
            return Response({'error': 'Record not found'}, status=404)
        serializer = RecordSerializer(record, data=request.data, partial=True)
        if not serializer.is_valid():
            return Response({'error': 'Invalid data', 'details': serializer.errors}, status=400)        
        serializer.save()
        return Response({'message': 'Record updated successfully'})

    def put(self, request, pk):
        # Update a specific record by ID
        try:
            record = Record.objects.get(pk=pk)
        except Record.DoesNotExist:
            return Response({'error': 'Record not found'}, status=404)
        serializer = RecordSerializer(record, data=request.data, partial=True)
        if not serializer.is_valid():
            return Response({'error': 'Invalid data', 'details': serializer.errors}, status=400)        
        serializer.save()
        return Response({'message': 'Record updated successfully'})

    def delete(self, request, pk):
        # Soft delete a specific record by ID
        try:
            record = Record.objects.get(pk=pk)
        except Record.DoesNotExist:
            return Response({'error': 'Record not found'}, status=404)
        record.delete()
        return Response({'message': 'Record deleted successfully'})