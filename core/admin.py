from django.contrib import admin
from .models import SchoolClass, Teacher, Student, Attendance, FeePayment, ActivityLog, ExamResult

admin.site.register(SchoolClass)
admin.site.register(Teacher)
admin.site.register(Student)
admin.site.register(Attendance)
admin.site.register(FeePayment)
admin.site.register(ActivityLog)
admin.site.register(ExamResult)
