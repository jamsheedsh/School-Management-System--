import os
import subprocess
import sys

def create_file(path, content):
    folder = os.path.dirname(path)
    if folder:
        os.makedirs(folder, exist_ok=True)
    with open(path, 'w', encoding='utf-8') as f:
        f.write(content.strip() + '\n')
    print(f"Created: {path}")

if not os.path.exists("manage.py"):
    subprocess.run([sys.executable, "-m", "django", "startproject", "school_project", "."], check=True)
if not os.path.exists("core"):
    subprocess.run([sys.executable, "manage.py", "startapp", "core"], check=True)

settings_code = """
from pathlib import Path
import os

BASE_DIR = Path(__file__).resolve().parent.parent
SECRET_KEY = 'django-insecure-school-management-system-secret-key'
DEBUG = True
ALLOWED_HOSTS = ['*']

INSTALLED_APPS = [
    'django.contrib.admin',
    'django.contrib.auth',
    'django.contrib.contenttypes',
    'django.contrib.sessions',
    'django.contrib.messages',
    'django.contrib.staticfiles',
    'core',
]

MIDDLEWARE = [
    'django.middleware.security.SecurityMiddleware',
    'django.contrib.sessions.middleware.SessionMiddleware',
    'django.middleware.common.CommonMiddleware',
    'django.middleware.csrf.CsrfViewMiddleware',
    'django.contrib.auth.middleware.AuthenticationMiddleware',
    'django.contrib.messages.middleware.MessageMiddleware',
    'django.middleware.clickjacking.XFrameOptionsMiddleware',
]

ROOT_URLCONF = 'school_project.urls'

TEMPLATES = [
    {
        'BACKEND': 'django.template.backends.django.DjangoTemplates',
        'DIRS': [BASE_DIR / 'templates'],
        'APP_DIRS': True,
        'OPTIONS': {
            'context_processors': [
                'django.template.context_processors.debug',
                'django.template.context_processors.request',
                'django.contrib.auth.context_processors.auth',
                'django.contrib.messages.context_processors.messages',
                'core.context_processors.ui_settings',
            ],
        },
    },
]

WSGI_APPLICATION = 'school_project.wsgi.application'

DATABASES = {
    'default': {
        'ENGINE': 'django.db.backends.sqlite3',
        'NAME': BASE_DIR / 'db.sqlite3',
    }
}

AUTH_PASSWORD_VALIDATORS = []
LANGUAGE_CODE = 'en-us'
TIME_ZONE = 'Asia/Kabul'
USE_I18N = True
USE_TZ = True

STATIC_URL = '/static/'
MEDIA_URL = '/media/'
MEDIA_ROOT = BASE_DIR / 'media'

LOGIN_URL = 'login'
LOGIN_REDIRECT_URL = 'dashboard'
LOGOUT_REDIRECT_URL = 'login'
DEFAULT_AUTO_FIELD = 'django.db.models.BigAutoField'
"""
create_file("school_project/settings.py", settings_code)

main_urls_code = """
from django.contrib import admin
from django.urls import path, include
from django.conf import settings
from django.conf.urls.static import static

urlpatterns = [
    path('admin/', admin.site.urls),
    path('', include('core.urls')),
] + static(settings.MEDIA_URL, document_root=settings.MEDIA_ROOT)
"""
create_file("school_project/urls.py", main_urls_code)

models_code = """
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
"""
create_file("core/models.py", models_code)

admin_code = """
from django.contrib import admin
from .models import SchoolClass, Teacher, Student, Attendance, FeePayment, ActivityLog

admin.site.register(SchoolClass)
admin.site.register(Teacher)
admin.site.register(Student)
admin.site.register(Attendance)
admin.site.register(FeePayment)
admin.site.register(ActivityLog)
"""
create_file("core/admin.py", admin_code)

translations_code = """
TRANSLATIONS = {
    'en': {
        'dir': 'ltr',
        'school_system': 'School Management System',
        'welcome_back': 'Welcome Back!',
        'sign_in_sub': 'Sign in to your account',
        'email_user': 'Username or Email Address',
        'password': 'Password',
        'login_btn': 'Log In',
        'manage_students': 'Manage Students',
        'manage_teachers': 'Manage Teachers',
        'track_attendance': 'Track Attendance',
        'manage_fees': 'Manage Fees',
        'generate_reports': 'Generate Reports',
        'system_settings': 'System Settings',
        'footer_tagline': 'Building a Better Future Together',
        'dashboard': 'Dashboard',
        'students': 'Students',
        'teachers': 'Teachers',
        'classes': 'Classes',
        'attendance': 'Attendance',
        'fees': 'Fees',
        'reports': 'Reports',
        'logout': 'Logout',
        'welcome_admin': 'Welcome, Admin',
        'today': 'Today',
        'total_students': 'Total Students',
        'total_teachers': 'Total Teachers',
        'total_classes': 'Total Classes',
        'attendance_rate': 'Attendance Rate',
        'academic_overview': 'Academic Overview',
        'this_semester': 'This Semester',
        'quick_actions': 'Quick Actions',
        'add_student': 'Add Student',
        'add_teacher': 'Add Teacher',
        'mark_attendance': 'Mark Attendance',
        'record_fees': 'Record Fees',
        'generate_report': 'Generate Report',
        'recent_activities': 'Recent Activities',
    },
    'fa': {
        'dir': 'rtl',
        'school_system': 'سیستم مدیریت مکتب',
        'welcome_back': 'خوش آمدید!',
        'sign_in_sub': 'وارد حساب کاربری خود شوید',
        'email_user': 'نام کاربری یا ایمیل',
        'password': 'رمز عبور',
        'login_btn': 'ورود به سیستم',
        'manage_students': 'مدیریت شاگردان',
        'manage_teachers': 'مدیریت اساتید',
        'track_attendance': 'پیگیری حاضری',
        'manage_fees': 'مدیریت فیس',
        'generate_reports': 'تولید گزارش‌ها',
        'system_settings': 'تنظیمات سیستم',
        'footer_tagline': 'ساختن آینده‌ای بهتر در کنار هم',
        'dashboard': 'داشبورد',
        'students': 'شاگردان',
        'teachers': 'اساتید',
        'classes': 'صنف‌ها',
        'attendance': 'حاضری',
        'fees': 'فیس و مالی',
        'reports': 'گزارش‌ها',
        'logout': 'خروج',
        'welcome_admin': 'خوش آمدید، مدیر سیستم',
        'today': 'امروز',
        'total_students': 'تعداد کل شاگردان',
        'total_teachers': 'تعداد کل اساتید',
        'total_classes': 'تعداد صنف‌ها',
        'attendance_rate': 'میزان حاضری',
        'academic_overview': 'نمای کلی تحصیلی',
        'this_semester': 'سمستر جاری',
        'quick_actions': 'دسترسی سریع',
        'add_student': 'افزودن شاگرد',
        'add_teacher': 'افزودن استاد',
        'mark_attendance': 'ثبت حاضری',
        'record_fees': 'ثبت فیس',
        'generate_report': 'گرفتن گزارش',
        'recent_activities': 'فعالیت‌های اخیر',
    },
    'ps': {
        'dir': 'rtl',
        'school_system': 'د ښوونځي مدیریت سیسټم',
        'welcome_back': 'ښه راغلاست!',
        'sign_in_sub': 'خپل حساب ته ننوځئ',
        'email_user': 'کارن نوم یا بریښنالیک',
        'password': 'پټنوم',
        'login_btn': 'ننوتل',
        'manage_students': 'د زده کوونکو مدیریت',
        'manage_teachers': 'د ښوونکو مدیریت',
        'track_attendance': 'د حاضرۍ څارنه',
        'manage_fees': 'د فیس مدیریت',
        'generate_reports': 'راپورونه جوړول',
        'system_settings': 'د سیسټم تنظیمات',
        'footer_tagline': 'په ګډه د یوې روښانه راتلونکې جوړول',
        'dashboard': 'ډشبورډ',
        'students': 'زده کوونکي',
        'teachers': 'ښوونکي',
        'classes': 'ټولګي',
        'attendance': 'حاضري',
        'fees': 'فیسونه',
        'reports': 'راپورونه',
        'logout': 'وتل',
        'welcome_admin': 'ښه راغلاست، مدیر',
        'today': 'نن',
        'total_students': 'ټول زده کوونکي',
        'total_teachers': 'ټول ښوونکي',
        'total_classes': 'ټول ټولګي',
        'attendance_rate': 'د حاضرۍ کچه',
        'academic_overview': 'تعلیمي عمومي کتنه',
        'this_semester': 'دا سمستر',
        'quick_actions': 'چټک عملونه',
        'add_student': 'زده کوونکی زیاتول',
        'add_teacher': 'ښوونکی زیاتول',
        'mark_attendance': 'حاضري ثبتول',
        'record_fees': 'فیس ثبتول',
        'generate_report': 'راپور اخیستل',
        'recent_activities': 'وروستي فعالیتونه',
    }
}

def ui_settings(request):
    lang = request.session.get('lang', 'en')
    if lang not in TRANSLATIONS:
        lang = 'en'
    return {'lang': lang, 't': TRANSLATIONS[lang], 'dir': TRANSLATIONS[lang]['dir']}
"""
create_file("core/context_processors.py", translations_code)

views_code = """
from django.shortcuts import render, redirect
from django.contrib.auth import authenticate, login, logout
from django.contrib.auth.decorators import login_required
from django.contrib import messages
from django.utils import timezone
from .models import Student, Teacher, SchoolClass, Attendance, ActivityLog

def set_language(request, lang_code):
    if lang_code in ['en', 'fa', 'ps']:
        request.session['lang'] = lang_code
    return redirect(request.META.get('HTTP_REFERER', 'dashboard'))

def login_view(request):
    if request.user.is_authenticated:
        return redirect('dashboard')
    if request.method == 'POST':
        username = request.POST.get('username')
        password = request.POST.get('password')
        user = authenticate(request, username=username, password=password)
        if user is not None:
            login(request, user)
            return redirect('dashboard')
        else:
            messages.error(request, 'Invalid username or password / نام کاربری یا رمز عبور اشتباه است')
    return render(request, 'login.html')

def logout_view(request):
    logout(request)
    return redirect('login')

@login_required
def dashboard_view(request):
    today = timezone.now().date()
    total_students = Student.objects.filter(is_active=True).count()
    total_teachers = Teacher.objects.filter(is_active=True).count()
    total_classes = SchoolClass.objects.count()
    today_att = Attendance.objects.filter(date=today)
    attendance_rate = round((today_att.filter(status='Present').count() / today_att.count()) * 100) if today_att.exists() else 98
    recent_activities = ActivityLog.objects.all()[:6]
    return render(request, 'dashboard.html', {
        'active_menu': 'dashboard',
        'today_date': today.strftime('%b %d, %Y'),
        'total_students': total_students,
        'total_teachers': total_teachers,
        'total_classes': total_classes,
        'attendance_rate': attendance_rate,
        'recent_activities': recent_activities,
    })

@login_required
def coming_soon(request, section):
    return render(request, 'coming_soon.html', {
        'active_menu': section,
        'section': section.capitalize(),
        'today_date': timezone.now().strftime('%b %d, %Y')
    })
"""
create_file("core/views.py", views_code)

app_urls_code = """
from django.urls import path
from . import views

urlpatterns = [
    path('', views.dashboard_view, name='dashboard'),
    path('login/', views.login_view, name='login'),
    path('logout/', views.logout_view, name='logout'),
    path('lang/<str:lang_code>/', views.set_language, name='set_language'),
    path('students/', views.coming_soon, {'section': 'students'}, name='students'),
    path('teachers/', views.coming_soon, {'section': 'teachers'}, name='teachers'),
    path('classes/', views.coming_soon, {'section': 'classes'}, name='classes'),
    path('attendance/', views.coming_soon, {'section': 'attendance'}, name='attendance'),
    path('fees/', views.coming_soon, {'section': 'fees'}, name='fees'),
    path('reports/', views.coming_soon, {'section': 'reports'}, name='reports'),
]
"""
create_file("core/urls.py", app_urls_code)

login_html = """<!DOCTYPE html>
<html lang="{{ lang }}" dir="{{ dir }}" class="light">
<head>
    <meta charset="UTF-8">
    <meta name="viewport" content="width=device-width, initial-scale=1.0">
    <title>{{ t.school_system }} - {{ t.login_btn }}</title>
    <script src="https://tailwindcss.com"></script>
    <link rel="stylesheet" href="https://cloudflare.com">
    <script>tailwind.config = { darkMode: 'class' }</script>
</head>
<body class="bg-gray-100 dark:bg-slate-900 min-h-screen flex items-center justify-center p-4 transition-colors">
    <div class="max-w-5xl w-full bg-white dark:bg-slate-800 rounded-2xl shadow-2xl overflow-hidden grid grid-cols-1 md:grid-cols-2">
        <div class="bg-gradient-to-br from-blue-800 via-blue-700 to-blue-900 text-white p-8 flex flex-col justify-between">
            <div class="text-center mt-4">
                <div class="w-20 h-20 mx-auto bg-white/15 rounded-full flex items-center justify-center mb-4 border-2 border-yellow-400">
                    <i class="fas fa-graduation-cap text-4xl text-yellow-400"></i>
                </div>
                <h1 class="text-3xl font-bold">{{ t.school_system }}</h1>
                <p class="text-blue-200 text-sm mt-2">Manage • Organize • Grow</p>
            </div>
            <div class="grid grid-cols-3 gap-3 my-8 text-center text-xs">
                <div class="bg-white/10 p-3 rounded-xl"><i class="fas fa-users text-xl mb-2"></i><p>{{ t.manage_students }}</p></div>
                <div class="bg-white/10 p-3 rounded-xl"><i class="fas fa-chalkboard-teacher text-xl mb-2"></i><p>{{ t.manage_teachers }}</p></div>
                <div class="bg-white/10 p-3 rounded-xl"><i class="fas fa-calendar-check text-xl mb-2"></i><p>{{ t.track_attendance }}</p></div>
                <div class="bg-white/10 p-3 rounded-xl"><i class="fas fa-dollar-sign text-xl mb-2"></i><p>{{ t.manage_fees }}</p></div>
                <div class="bg-white/10 p-3 rounded-xl"><i class="fas fa-chart-bar text-xl mb-2"></i><p>{{ t.generate_reports }}</p></div>
                <div class="bg-white/10 p-3 rounded-xl"><i class="fas fa-cog text-xl mb-2"></i><p>{{ t.system_settings }}</p></div>
            </div>
            <p class="text-center text-xs text-blue-200">{{ t.footer_tagline }}</p>
        </div>
        <div class="p-8 md:p-12 flex flex-col justify-between">
            <div class="flex justify-between items-center mb-6">
                <div class="flex gap-1 text-xs font-semibold">
                    <a href="{% url 'set_language' 'en' %}" class="px-2.5 py-1 rounded {% if lang == 'en' %}bg-blue-600 text-white{% else %}bg-gray-200 dark:bg-slate-700 dark:text-gray-200{% endif %}">EN</a>
                    <a href="{% url 'set_language' 'fa' %}" class="px-2.5 py-1 rounded {% if lang == 'fa' %}bg-blue-600 text-white{% else %}bg-gray-200 dark:bg-slate-700 dark:text-gray-200{% endif %}">دری</a>
                    <a href="{% url 'set_language' 'ps' %}" class="px-2.5 py-1 rounded {% if lang == 'ps' %}bg-blue-600 text-white{% else %}bg-gray-200 dark:bg-slate-700 dark:text-gray-200{% endif %}">پښتو</a>
                </div>
                <button onclick="toggleTheme()" class="p-2 rounded-lg bg-gray-100 dark:bg-slate-700 text-gray-700 dark:text-yellow-400">
                    <i class="fas fa-moon dark:hidden"></i><i class="fas fa-sun hidden dark:inline"></i>
                </button>
            </div>
            <div>
                <h2 class="text-3xl font-bold text-blue-900 dark:text-white text-center">{{ t.welcome_back }}</h2>
                <p class="text-gray-500 dark:text-gray-400 text-center text-sm mt-1 mb-6">{{ t.sign_in_sub }}</p>
                {% if messages %}{% for message in messages %}<div class="mb-4 p-3 rounded-lg bg-red-100 text-red-700 text-sm text-center">{{ message }}</div>{% endfor %}{% endif %}
                <form method="POST" class="space-y-4">
                    {% csrf_token %}
                    <input type="text" name="username" required placeholder="{{ t.email_user }}" class="w-full px-4 py-3 rounded-xl border border-gray-300 dark:border-slate-600 dark:bg-slate-700 dark:text-white">
                    <input type="password" name="password" required placeholder="{{ t.password }}" class="w-full px-4 py-3 rounded-xl border border-gray-300 dark:border-slate-600 dark:bg-slate-700 dark:text-white">
                    <button type="submit" class="w-full py-3 bg-blue-700 hover:bg-blue-800 text-white font-bold rounded-xl shadow-lg">{{ t.login_btn }}</button>
                </form>
            </div>
            <p class="text-center text-xs text-gray-400 mt-8">© 2026 {{ t.school_system }}</p>
        </div>
    </div>
    <script>
        if (localStorage.getItem('theme') === 'dark') document.documentElement.classList.add('dark');
        function toggleTheme() {
            document.documentElement.classList.toggle('dark');
            localStorage.setItem('theme', document.documentElement.classList.contains('dark') ? 'dark' : 'light');
        }
    </script>
</body>
</html>"""
create_file("templates/login.html", login_html)
base_html = """<!DOCTYPE html>
<html lang="{{ lang }}" dir="{{ dir }}" class="light">
<head>
    <meta charset="UTF-8">
    <meta name="viewport" content="width=device-width, initial-scale=1.0">
    <title>{{ t.school_system }}</title>
    <script src="https://tailwindcss.com"></script>
    <script src="https://jsdelivr.net"></script>
    <link rel="stylesheet" href="https://cloudflare.com">
    <script>tailwind.config = { darkMode: 'class' }</script>
</head>
<body class="bg-slate-100 dark:bg-slate-900 text-slate-800 dark:text-slate-100 min-h-screen flex transition-colors">
    <aside class="w-64 bg-gradient-to-b from-blue-900 to-blue-800 text-white flex flex-col justify-between shrink-0 shadow-xl">
        <div>
            <div class="p-6 text-center border-b border-blue-700/60">
                <div class="w-16 h-16 mx-auto bg-white/10 rounded-full flex items-center justify-center mb-3 border-2 border-yellow-400">
                    <i class="fas fa-graduation-cap text-3xl text-yellow-400"></i>
                </div>
                <h2 class="font-bold text-lg">{{ t.school_system }}</h2>
            </div>
            <nav class="p-4 space-y-1.5 text-sm font-medium">
                <a href="{% url 'dashboard' %}" class="flex items-center gap-3 px-4 py-3 rounded-xl {% if active_menu == 'dashboard' %}bg-blue-600{% else %}hover:bg-blue-700/50 text-blue-100{% endif %}"><i class="fas fa-home w-5"></i><span>{{ t.dashboard }}</span></a>
                <a href="{% url 'students' %}" class="flex items-center gap-3 px-4 py-3 rounded-xl {% if active_menu == 'students' %}bg-blue-600{% else %}hover:bg-blue-700/50 text-blue-100{% endif %}"><i class="fas fa-user-graduate w-5"></i><span>{{ t.students }}</span></a>
                <a href="{% url 'teachers' %}" class="flex items-center gap-3 px-4 py-3 rounded-xl {% if active_menu == 'teachers' %}bg-blue-600{% else %}hover:bg-blue-700/50 text-blue-100{% endif %}"><i class="fas fa-chalkboard-teacher w-5"></i><span>{{ t.teachers }}</span></a>
                <a href="{% url 'classes' %}" class="flex items-center gap-3 px-4 py-3 rounded-xl {% if active_menu == 'classes' %}bg-blue-600{% else %}hover:bg-blue-700/50 text-blue-100{% endif %}"><i class="fas fa-book-open w-5"></i><span>{{ t.classes }}</span></a>
                <a href="{% url 'attendance' %}" class="flex items-center gap-3 px-4 py-3 rounded-xl {% if active_menu == 'attendance' %}bg-blue-600{% else %}hover:bg-blue-700/50 text-blue-100{% endif %}"><i class="fas fa-calendar-check w-5"></i><span>{{ t.attendance }}</span></a>
                <a href="{% url 'fees' %}" class="flex items-center gap-3 px-4 py-3 rounded-xl {% if active_menu == 'fees' %}bg-blue-600{% else %}hover:bg-blue-700/50 text-blue-100{% endif %}"><i class="fas fa-file-invoice-dollar w-5"></i><span>{{ t.fees }}</span></a>
                <a href="{% url 'reports' %}" class="flex items-center gap-3 px-4 py-3 rounded-xl {% if active_menu == 'reports' %}bg-blue-600{% else %}hover:bg-blue-700/50 text-blue-100{% endif %}"><i class="fas fa-chart-pie w-5"></i><span>{{ t.reports }}</span></a>
            </nav>
        </div>
        <div class="p-4 border-t border-blue-700/60">
            <a href="{% url 'logout' %}" class="flex items-center gap-3 px-4 py-3 rounded-xl bg-blue-950/50 hover:bg-red-600 text-blue-100 text-sm"><i class="fas fa-sign-out-alt w-5"></i><span>{{ t.logout }}</span></a>
        </div>
    </aside>
    <div class="flex-1 flex flex-col overflow-x-hidden">
        <header class="bg-white dark:bg-slate-800 shadow-sm px-6 py-4 flex justify-between items-center">
            <div>
                <h1 class="text-xl font-bold">{{ t.welcome_admin }} 👋</h1>
                <p class="text-xs text-slate-500 dark:text-slate-400">{{ t.school_system }}</p>
            </div>
            <div class="flex items-center gap-3">
                <div class="flex bg-slate-100 dark:bg-slate-700 p-1 rounded-lg text-xs font-bold">
                    <a href="{% url 'set_language' 'en' %}" class="px-2.5 py-1 rounded {% if lang == 'en' %}bg-blue-600 text-white{% endif %}">EN</a>
                    <a href="{% url 'set_language' 'fa' %}" class="px-2.5 py-1 rounded {% if lang == 'fa' %}bg-blue-600 text-white{% endif %}">دری</a>
                    <a href="{% url 'set_language' 'ps' %}" class="px-2.5 py-1 rounded {% if lang == 'ps' %}bg-blue-600 text-white{% endif %}">پښتو</a>
                </div>
                <button onclick="toggleTheme()" class="p-2.5 rounded-xl bg-slate-100 dark:bg-slate-700 text-slate-700 dark:text-yellow-400">
                    <i class="fas fa-moon dark:hidden"></i><i class="fas fa-sun hidden dark:inline"></i>
                </button>
                <div class="bg-slate-100 dark:bg-slate-700 px-3 py-2 rounded-xl text-xs font-semibold">{{ today_date }}</div>
            </div>
        </header>
        <main class="p-6 flex-1">
            {% if messages %}{% for msg in messages %}<div class="mb-4 p-3 rounded-xl bg-emerald-100 text-emerald-800 text-sm">{{ msg }}</div>{% endfor %}{% endif %}
            {% block content %}{% endblock %}
        </main>
    </div>
    <script>
        if (localStorage.getItem('theme') === 'dark') document.documentElement.classList.add('dark');
        function toggleTheme() {
            document.documentElement.classList.toggle('dark');
            localStorage.setItem('theme', document.documentElement.classList.contains('dark') ? 'dark' : 'light');
        }
    </script>
</body>
</html>"""
create_file("templates/base.html", base_html)
dashboard_html = """{% extends 'base.html' %}
{% block content %}
<div class="grid grid-cols-1 sm:grid-cols-2 lg:grid-cols-4 gap-5 mb-6">
    <div class="bg-gradient-to-r from-blue-600 to-blue-500 text-white p-5 rounded-2xl shadow-lg flex items-center gap-4">
        <div class="w-12 h-12 bg-white/20 rounded-xl flex items-center justify-center text-2xl"><i class="fas fa-users"></i></div>
        <div><h3 class="text-2xl font-bold">{{ total_students }}</h3><p class="text-xs text-blue-100">{{ t.total_students }}</p></div>
    </div>
    <div class="bg-gradient-to-r from-emerald-500 to-teal-500 text-white p-5 rounded-2xl shadow-lg flex items-center gap-4">
        <div class="w-12 h-12 bg-white/20 rounded-xl flex items-center justify-center text-2xl"><i class="fas fa-user-tie"></i></div>
        <div><h3 class="text-2xl font-bold">{{ total_teachers }}</h3><p class="text-xs text-emerald-100">{{ t.total_teachers }}</p></div>
    </div>
    <div class="bg-gradient-to-r from-purple-600 to-indigo-500 text-white p-5 rounded-2xl shadow-lg flex items-center gap-4">
        <div class="w-12 h-12 bg-white/20 rounded-xl flex items-center justify-center text-2xl"><i class="fas fa-book-open"></i></div>
        <div><h3 class="text-2xl font-bold">{{ total_classes }}</h3><p class="text-xs text-purple-100">{{ t.total_classes }}</p></div>
    </div>
    <div class="bg-gradient-to-r from-amber-500 to-orange-400 text-white p-5 rounded-2xl shadow-lg flex items-center gap-4">
        <div class="w-12 h-12 bg-white/20 rounded-xl flex items-center justify-center text-2xl"><i class="fas fa-calendar-check"></i></div>
        <div><h3 class="text-2xl font-bold">{{ attendance_rate }}%</h3><p class="text-xs text-amber-100">{{ t.attendance_rate }}</p></div>
    </div>
</div>
<div class="grid grid-cols-1 lg:grid-cols-3 gap-6 mb-6">
    <div class="lg:col-span-2 bg-white dark:bg-slate-800 p-6 rounded-2xl shadow-sm">
        <h3 class="font-bold mb-4"><i class="fas fa-chart-line text-blue-600 me-2"></i>{{ t.academic_overview }}</h3>
        <div class="h-64"><canvas id="academicChart"></canvas></div>
    </div>
    <div class="bg-white dark:bg-slate-800 p-6 rounded-2xl shadow-sm">
        <h3 class="font-bold mb-4"><i class="fas fa-bolt text-amber-500 me-2"></i>{{ t.quick_actions }}</h3>
        <div class="grid grid-cols-2 gap-3 text-center text-xs font-semibold">
            <a href="{% url 'students' %}" class="p-4 rounded-xl bg-slate-50 dark:bg-slate-700/60 hover:bg-blue-50"><i class="fas fa-user-plus text-2xl text-blue-600 mb-2 block"></i>{{ t.add_student }}</a>
            <a href="{% url 'teachers' %}" class="p-4 rounded-xl bg-slate-50 dark:bg-slate-700/60 hover:bg-emerald-50"><i class="fas fa-chalkboard-teacher text-2xl text-emerald-600 mb-2 block"></i>{{ t.add_teacher }}</a>
            <a href="{% url 'attendance' %}" class="p-4 rounded-xl bg-slate-50 dark:bg-slate-700/60 hover:bg-purple-50"><i class="fas fa-check-square text-2xl text-purple-600 mb-2 block"></i>{{ t.mark_attendance }}</a>
            <a href="{% url 'fees' %}" class="p-4 rounded-xl bg-slate-50 dark:bg-slate-700/60 hover:bg-teal-50"><i class="fas fa-dollar-sign text-2xl text-teal-600 mb-2 block"></i>{{ t.record_fees }}</a>
            <a href="{% url 'reports' %}" class="p-4 rounded-xl bg-slate-50 dark:bg-slate-700/60 hover:bg-indigo-50"><i class="fas fa-chart-bar text-2xl text-indigo-600 mb-2 block"></i>{{ t.generate_report }}</a>
            <a href="{% url 'classes' %}" class="p-4 rounded-xl bg-slate-50 dark:bg-slate-700/60 hover:bg-slate-200"><i class="fas fa-layer-group text-2xl text-slate-600 dark:text-slate-300 mb-2 block"></i>{{ t.classes }}</a>
        </div>
    </div>
</div>
<div class="bg-white dark:bg-slate-800 p-6 rounded-2xl shadow-sm">
    <h3 class="font-bold mb-4"><i class="fas fa-bell text-blue-600 me-2"></i>{{ t.recent_activities }}</h3>
    <div class="divide-y divide-slate-100 dark:divide-slate-700 text-sm">
        {% for act in recent_activities %}
        <div class="py-3 flex justify-between"><span>{{ act.message }}</span><span class="text-xs text-slate-400">{{ act.created_at|timesince }} ago</span></div>
        {% empty %}
        <div class="py-3 text-slate-400 text-xs">System ready. / سیستم آماده است.</div>
        {% endfor %}
    </div>
</div>
<script>
    new Chart(document.getElementById('academicChart'), {
        type: 'line',
        data: { labels: ['Aug', 'Sep', 'Oct', 'Nov', 'Dec'], datasets: [{ label: 'Progress', data:, borderColor: '#2563eb', tension: 0.4 }] },
        options: { responsive: true, maintainAspectRatio: false }
    });
</script>
{% endblock %}"""
create_file("templates/dashboard.html", dashboard_html)

coming_soon_html = """{% extends 'base.html' %}
{% block content %}
<div class="bg-white dark:bg-slate-800 p-10 rounded-2xl text-center">
    <h2 class="text-2xl font-bold mb-2">{{ section }}</h2>
    <p class="text-slate-500">Ready for Part 2 & Part 3</p>
</div>
{% endblock %}"""
create_file("templates/coming_soon.html", coming_soon_html)
print("Part 1 completed successfully!")
