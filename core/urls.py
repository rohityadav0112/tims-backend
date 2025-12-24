from django.urls import path
from .views import LogoutAPI
from .views import (
    StudentListAPI,
    TeacherListAPI,
    CourseListAPI,
    AdminDashboardAPI,
    TeacherDashboardAPI,
    StudentDashboardAPI,
)

urlpatterns = [
    path('students/', StudentListAPI.as_view()),
    path('teachers/', TeacherListAPI.as_view()),
    path('courses/', CourseListAPI.as_view()),

    path('dashboard/admin/', AdminDashboardAPI.as_view()),
    path('dashboard/teacher/', TeacherDashboardAPI.as_view()),
    path('dashboard/student/', StudentDashboardAPI.as_view()),
]

urlpatterns += [
    path('logout/', LogoutAPI.as_view()),
]