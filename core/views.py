from rest_framework import generics
from .models import StudentProfile, TeacherProfile, Course
from rest_framework.views import APIView
from rest_framework.response import Response
from rest_framework.permissions import IsAuthenticated
from django.db.models import Sum
from django.db.models import Count, Q

from .serializers import (
    StudentProfileSerializer,
    TeacherProfileSerializer,
    CourseSerializer,
)
from .permissions import IsAdmin
from .models import (
    StudentProfile,
    TeacherProfile,
    Course,
    Batch,
    Enrollment,
    Attendance,
    Fee,
    User,
)

from .permissions import IsAdmin, IsTeacher, IsStudent

from rest_framework_simplejwt.views import TokenObtainPairView
from .serializers import CustomTokenObtainPairSerializer

from rest_framework_simplejwt.tokens import RefreshToken
from rest_framework.permissions import IsAuthenticated
from rest_framework.views import APIView
from rest_framework.response import Response


class StudentListAPI(generics.ListAPIView):
    queryset = StudentProfile.objects.all()
    serializer_class = StudentProfileSerializer
    permission_classes = [IsAdmin]


class TeacherListAPI(generics.ListAPIView):
    queryset = TeacherProfile.objects.all()
    serializer_class = TeacherProfileSerializer
    permission_classes = [IsAdmin]


class CourseListAPI(generics.ListAPIView):
    queryset = Course.objects.filter(is_active=True)
    serializer_class = CourseSerializer


class AdminDashboardAPI(APIView):
    permission_classes = [IsAdmin]

    def get(self, request):
        total_students = StudentProfile.objects.count()
        total_teachers = TeacherProfile.objects.count()
        total_courses = Course.objects.count()

        # 🔹 Fees aggregation
        total_paid_fees = Fee.objects.aggregate(
            total=Sum('paid_amount')
        )['total'] or 0

        total_amount_fees = Fee.objects.aggregate(
            total=Sum('total_amount')
        )['total'] or 0

        total_pending_fees = total_amount_fees - total_paid_fees

        # 🔹 Attendance aggregation
        attendance_total = Attendance.objects.count()
        attendance_present = Attendance.objects.filter(is_present=True).count()

        attendance_percentage = (
            (attendance_present / attendance_total) * 100
            if attendance_total > 0 else 0
        )

        return Response({
            "total_students": total_students,
            "total_teachers": total_teachers,
            "total_courses": total_courses,
            "total_paid_fees": total_paid_fees,
            "total_pending_fees": total_pending_fees,
            "attendance_percentage": round(attendance_percentage, 2),
        })



class TeacherDashboardAPI(APIView):
    permission_classes = [IsTeacher]

    def get(self, request):
        teacher = TeacherProfile.objects.get(user=request.user)
        batches = Batch.objects.filter(teacher=teacher)

        student_count = Enrollment.objects.filter(
            batch__in=batches
        ).count()

        return Response({
            "teacher": request.user.username,
            "batches": batches.count(),
            "students": student_count,
        })


class StudentDashboardAPI(APIView):
    permission_classes = [IsStudent]

    def get(self, request):
        student = StudentProfile.objects.get(user=request.user)

        enrollment = Enrollment.objects.filter(student=student).first()
        fee = Fee.objects.filter(student=student).first()

        attendance_total = Attendance.objects.filter(student=student).count()
        attendance_present = Attendance.objects.filter(
            student=student, is_present=True
        ).count()

        attendance_percentage = (
            (attendance_present / attendance_total) * 100
            if attendance_total > 0 else 0
        )

        return Response({
            "student": request.user.username,
            "batch": str(enrollment.batch) if enrollment else None,
            "pending_fee": fee.pending_amount if fee else 0,
            "attendance_percentage": round(attendance_percentage, 2),
        })


class LogoutAPI(APIView):
    permission_classes = [IsAuthenticated]

    def post(self, request):
        try:
            refresh = request.data.get("refresh")
            token = RefreshToken(refresh)
            token.blacklist()
            return Response({"detail": "Logged out successfully"})
        except Exception:
            return Response({"detail": "Invalid token"}, status=400)
        

class CustomTokenObtainPairView(TokenObtainPairView):
    serializer_class = CustomTokenObtainPairSerializer
