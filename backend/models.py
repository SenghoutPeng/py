from django.db import models

# Create your models here.
class Department(models.Model):
    name = models.CharField(max_length=100)

    class Meta:
        db_table = 'departments'
        managed = False

class Student(models.Model):
    student_code = models.CharField(max_length=20)
    name = models.CharField(max_length=100)
    email = models.CharField(max_length=100)
    department = models.ForeignKey(Department, on_delete=models.CASCADE)
    created_at = models.DateTimeField(auto_now_add=True)
    class Meta:
        db_table = 'students'
        managed = False