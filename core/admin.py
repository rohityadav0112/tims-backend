from django.contrib import admin
from .models import (
    User,
    StudentProfile,
    TeacherProfile,
    Course,
    Batch,
    Enrollment,
    Attendance,
    Fee,
)

@admin.register(Fee)
class FeeAdmin(admin.ModelAdmin):
    list_display = ('student', 'total_amount', 'paid_amount', 'pending_amount')
    readonly_fields = ('pending_amount',)

admin.site.register(User)
admin.site.register(StudentProfile)
admin.site.register(TeacherProfile)
admin.site.register(Course)
admin.site.register(Batch)
admin.site.register(Enrollment)
admin.site.register(Attendance)