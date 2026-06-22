from django.urls import path
from backend import views

urlpatterns = [
    path('refresh/students/', views.update_student_cache),
    path('api/departments/', views.api_departments),
    path('api/departments/<int:id>/', views.api_department_detail),
    path('api/students/', views.api_students),
    path('api/students/<int:id>/', views.api_student_detail),
]
