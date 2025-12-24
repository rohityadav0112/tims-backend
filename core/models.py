from django.contrib.auth.models import AbstractUser
from django.db import models


class User(AbstractUser):
    class Role(models.TextChoices):
        ADMIN = "ADMIN", "Admin"
        TEACHER = "TEACHER", "Teacher"
        STUDENT = "STUDENT", "Student"

    role = models.CharField(
        max_length=20,
        choices=Role.choices,
        default=Role.STUDENT
    )

    def __str__(self):
        return f"{self.username} ({self.role})"


class StudentProfile(models.Model):
    user = models.OneToOneField(
        User,
        on_delete=models.CASCADE,
        limit_choices_to={'role': User.Role.STUDENT}
    )
    phone = models.CharField(max_length=15)
    address = models.TextField(blank=True)
    joined_on = models.DateField(auto_now_add=True)
    is_active = models.BooleanField(default=True)

    def __str__(self):
        return f"Student: {self.user.username}"


class TeacherProfile(models.Model):
    user = models.OneToOneField(
        User,
        on_delete=models.CASCADE,
        limit_choices_to={'role': User.Role.TEACHER}
    )
    phone = models.CharField(max_length=15)
    expertise = models.CharField(max_length=100)
    salary = models.DecimalField(max_digits=10, decimal_places=2)
    joined_on = models.DateField(auto_now_add=True)
    is_active = models.BooleanField(default=True)

    def __str__(self):
        return f"Teacher: {self.user.username}"
    

class Course(models.Model):
    name = models.CharField(max_length=100)
    description = models.TextField(blank=True)
    duration_weeks = models.PositiveIntegerField()
    fee = models.DecimalField(max_digits=10, decimal_places=2)
    is_active = models.BooleanField(default=True)

    def __str__(self):
        return self.name


class Batch(models.Model):
    course = models.ForeignKey(Course, on_delete=models.CASCADE)
    teacher = models.ForeignKey(
        TeacherProfile,
        on_delete=models.SET_NULL,
        null=True,
        blank=True
    )
    start_date = models.DateField()
    end_date = models.DateField()
    time_slot = models.CharField(max_length=50)  # e.g. "7–9 PM"
    is_active = models.BooleanField(default=True)

    def __str__(self):
        return f"{self.course.name} ({self.time_slot})"


class Enrollment(models.Model):
    student = models.ForeignKey(StudentProfile, on_delete=models.CASCADE)
    batch = models.ForeignKey(Batch, on_delete=models.CASCADE)
    enrolled_on = models.DateField(auto_now_add=True)
    is_active = models.BooleanField(default=True)

    class Meta:
        unique_together = ('student', 'batch')

    def __str__(self):
        return f"{self.student.user.username} → {self.batch}"


class Attendance(models.Model):
    student = models.ForeignKey(StudentProfile, on_delete=models.CASCADE)
    batch = models.ForeignKey(Batch, on_delete=models.CASCADE)
    date = models.DateField()
    is_present = models.BooleanField(default=True)

    class Meta:
        unique_together = ('student', 'batch', 'date')

    def __str__(self):
        return f"{self.student.user.username} | {self.batch} | {self.date}"

class Fee(models.Model):
    student = models.ForeignKey(StudentProfile, on_delete=models.CASCADE)
    total_amount = models.PositiveIntegerField(null=True, blank=True)
    paid_amount = models.PositiveIntegerField(default=0)

    @property
    def pending_amount(self):
        total = self.total_amount or 0
        paid = self.paid_amount or 0
        return total - paid

    def __str__(self):
        return f"Fee: {self.student.user.username}"

