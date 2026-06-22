from django.http import JsonResponse
from django.conf import settings
from django.views.decorators.csrf import csrf_exempt
from django.shortcuts import get_object_or_404
from .models import Department, Student
import redis
import json


# Central Service / Cache Manager
def update_student_cache():
    students = (
        Student.objects.select_related("department")
        .all()
        .order_by("-created_at")
    )

    data = [
        {
            "student_code": student.student_code,
            "name": student.name,
            "email": student.email,
            "department": student.department.name if student.department else None,
        }
        for student in students
    ]

    redis_client = redis.Redis(
        host=settings.REDIS_HOST,
        port=6379,
        decode_responses=True,
    )

    redis_client.set("students:all", json.dumps(data))

    return len(data)


# Manual cache refresh
def refresh_student_cache(request):
    count = update_student_cache()

    return JsonResponse({
        "success": True,
        "count": count,
    })


@csrf_exempt
def api_departments(request):
    if request.method == "GET":
        departments = Department.objects.all().order_by("id")

        data = [
            {
                "id": department.id,
                "name": department.name,
            }
            for department in departments
        ]

        return JsonResponse({"departments": data})

    elif request.method == "POST":
        name = request.POST.get("name")

        if not name:
            return JsonResponse(
                {"error": "Name is required"},
                status=400,
            )

        department = Department.objects.create(name=name)

        return JsonResponse({
            "success": True,
            "id": department.id,
        })


@csrf_exempt
def api_department_detail(request, id):
    department = get_object_or_404(Department, id=id)

    if request.method == "GET":
        return JsonResponse({
            "id": department.id,
            "name": department.name,
        })

    elif request.method == "POST":
        action = request.POST.get("action")

        if action == "edit":
            name = request.POST.get("name")

            if not name:
                return JsonResponse(
                    {"error": "Name is required"},
                    status=400,
                )

            department.name = name
            department.save()

            return JsonResponse({"success": True})

        elif action == "delete":
            department.delete()

            return JsonResponse({"success": True})

        return JsonResponse(
            {"error": "Invalid action"},
            status=400,
        )


@csrf_exempt
def api_students(request):
    if request.method == "GET":
        students = (
            Student.objects.select_related("department")
            .all()
            .order_by("-created_at")
        )

        data = [
            {
                "id": student.id,
                "student_code": student.student_code,
                "name": student.name,
                "email": student.email,
                "department_id": (
                    student.department.id
                    if student.department
                    else None
                ),
                "department_name": (
                    student.department.name
                    if student.department
                    else None
                ),
            }
            for student in students
        ]

        return JsonResponse({"students": data})

    elif request.method == "POST":
        student_code = request.POST.get("student_code")
        name = request.POST.get("name")
        email = request.POST.get("email")
        department_id = request.POST.get("department_id")

        if not all([student_code, name, email, department_id]):
            return JsonResponse(
                {"error": "Missing required fields"},
                status=400,
            )

        department = get_object_or_404(
            Department,
            id=department_id,
        )

        student = Student.objects.create(
            student_code=student_code,
            name=name,
            email=email,
            department=department,
        )

        update_student_cache()

        return JsonResponse({
            "success": True,
            "id": student.id,
        })


@csrf_exempt
def api_student_detail(request, id):
    student = get_object_or_404(Student, id=id)

    if request.method == "GET":
        return JsonResponse({
            "id": student.id,
            "student_code": student.student_code,
            "name": student.name,
            "email": student.email,
            "department_id": (
                student.department.id
                if student.department
                else None
            ),
            "department_name": (
                student.department.name
                if student.department
                else None
            ),
        })

    elif request.method == "POST":
        action = request.POST.get("action")

        if action == "edit":
            student.student_code = request.POST.get("student_code")
            student.name = request.POST.get("name")
            student.email = request.POST.get("email")

            department_id = request.POST.get("department_id")

            if department_id:
                student.department = get_object_or_404(
                    Department,
                    id=department_id,
                )

            student.save()

            update_student_cache()

            return JsonResponse({"success": True})

        elif action == "delete":
            student.delete()

            update_student_cache()

            return JsonResponse({"success": True})

        return JsonResponse(
            {"error": "Invalid action"},
            status=400,
        )