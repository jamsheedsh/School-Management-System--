from django.urls import path
from . import views

urlpatterns = [
    path('', views.dashboard_view, name='dashboard'),
    path('login/', views.login_view, name='login'),
    path('logout/', views.logout_view, name='logout'),
    path('lang/<str:lang_code>/', views.set_language, name='set_language'),
    path('classes/', views.classes_view, name='classes'),
    path('classes/delete/<int:pk>/', views.delete_class, name='delete_class'),
    path('students/', views.students_view, name='students'),
    path('students/delete/<int:pk>/', views.delete_student, name='delete_student'),
    path('students/export/', views.export_students_csv, name='export_students'),
    path('teachers/', views.teachers_view, name='teachers'),
    path('teachers/delete/<int:pk>/', views.delete_teacher, name='delete_teacher'),
    path('attendance/', views.attendance_view, name='attendance'),
    path('fees/', views.fees_view, name='fees'),
    path('fees/delete/<int:pk>/', views.delete_fee, name='delete_fee'),
    path('fees/export/', views.export_fees_csv, name='export_fees'),
    path('grades/', views.grades_view, name='grades'),
    path('grades/delete/<int:pk>/', views.delete_grade, name='delete_grade'),
    path('reports/', views.reports_view, name='reports'),
]
