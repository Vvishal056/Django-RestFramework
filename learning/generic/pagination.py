from rest_framework.pagination import PageNumberPagination,LimitOffsetPagination,CursorPagination

class CustomPagination(PageNumberPagination):
    page_size = 10 
    page_size_query_param = 'page_size'
    max_page_size = 100

class Custom2Pagination(LimitOffsetPagination):
    default_limit = 10 
    max_limit = 100

class CustomCursorPagination(CursorPagination):
    page_size =10
    ordering = '-created_at'