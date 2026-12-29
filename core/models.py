from django.db import models
from django.utils import timezone

class SchoolClass(models.Model):
    name = models.CharField(max_length=100, unique=True)
    section = models.CharField(max_length=50, blank=True, default='A')
    room_number = models.CharField(max_length=50, blank=True)
    monthly_fee = models.DecimalField(max_digits=10, decimal_places=2, default=1000.00)
    created_at = models.DateTimeField(auto_now_add=True)

    def __str__(self):
        return f"{self.name} ({self.section})" if self.section else self.name

class Teacher(models.Model):
    GENDER_CHOICES = [('Male', 'Male'), ('Female', 'Female')]
    teacher_id = models.CharField(max_length=20, unique=True)
    full_name = models.CharField(max_length=150)
    subject = models.CharField(max_length=100)
    phone = models.CharField(max_length=30)
    gender = models.CharField(max_length=10, choices=GENDER_CHOICES, default='Male')
    photo = models.ImageField(upload_to='teachers/', blank=True, null=True)
    is_active = models.BooleanField(default=True)
    created_at = models.DateTimeField(auto_now_add=True)

    def __str__(self):
        return f"{self.teacher_id} - {self.full_name}"

class Student(models.Model):
    GENDER_CHOICES = [('Male', 'Male'), ('Female', 'Female')]
    student_id = models.CharField(max_length=20, unique=True)
    full_name = models.CharField(max_length=150)
    school_class = models.ForeignKey(SchoolClass, on_delete=models.SET_NULL, null=True, related_name='students')
    gender = models.CharField(max_length=10, choices=GENDER_CHOICES, default='Male')
    parent_phone = models.CharField(max_length=30, blank=True)
    photo = models.ImageField(upload_to='students/', blank=True, null=True)
    is_active = models.BooleanField(default=True)
    created_at = models.DateTimeField(auto_now_add=True)

    def __str__(self):
        return f"{self.student_id} - {self.full_name}"

class Attendance(models.Model):
    STATUS_CHOICES = [('Present', 'Present'), ('Absent', 'Absent'), ('Late', 'Late')]
    student = models.ForeignKey(Student, on_delete=models.CASCADE, related_name='attendances')
    school_class = models.ForeignKey(SchoolClass, on_delete=models.CASCADE)
    date = models.DateField(default=timezone.now)
    status = models.CharField(max_length=10, choices=STATUS_CHOICES, default='Present')

    class Meta:
        unique_together = ('student', 'date')

class FeePayment(models.Model):
    STATUS_CHOICES = [('Paid', 'Paid'), ('Partial', 'Partial'), ('Unpaid', 'Unpaid')]
    student = models.ForeignKey(Student, on_delete=models.CASCADE, related_name='payments')
    month = models.CharField(max_length=50)
    amount_due = models.DecimalField(max_digits=10, decimal_places=2)
    amount_paid = models.DecimalField(max_digits=10, decimal_places=2)
    payment_date = models.DateField(default=timezone.now)
    status = models.CharField(max_length=15, choices=STATUS_CHOICES, default='Paid')

    @property
    def balance(self):
        return self.amount_due - self.amount_paid

class ActivityLog(models.Model):
    message = models.CharField(max_length=255)
    icon_type = models.CharField(max_length=20, default='student')
    created_at = models.DateTimeField(auto_now_add=True)

    class Meta:
        ordering = ['-created_at']
        
class ExamResult(models.Model):
    student = models.ForeignKey(Student, on_delete=models.CASCADE, related_name='results')
    subject = models.CharField(max_length=100)
    exam_type = models.CharField(max_length=50, default='Midterm')
    marks_obtained = models.DecimalField(max_digits=5, decimal_places=2)
    total_marks = models.DecimalField(max_digits=5, decimal_places=2, default=100.00)
    created_at = models.DateTimeField(auto_now_add=True)

    @property
    def percentage(self):
        return round((self.marks_obtained / self.total_marks) * 100, 1) if self.total_marks > 0 else 0

    @property
    def is_passed(self):
        return self.percentage >= 50

