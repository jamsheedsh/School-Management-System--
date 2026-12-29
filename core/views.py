import csv
from decimal import Decimal
from django.http import HttpResponse
from django.shortcuts import render, redirect, get_object_or_404
from django.contrib.auth import authenticate, login, logout
from django.contrib.auth.decorators import login_required
from django.contrib import messages
from django.utils import timezone
from django.db.models import Q, Sum, F
from .models import Student, Teacher, SchoolClass, Attendance, FeePayment, ActivityLog, ExamResult

def set_language(request, lang_code):
    if lang_code in ['en', 'fa', 'ps']:
        request.session['lang'] = lang_code
    return redirect(request.META.get('HTTP_REFERER', 'dashboard'))

def login_view(request):
    if request.user.is_authenticated:
        return redirect('dashboard')
    if request.method == 'POST':
        user = authenticate(request, username=request.POST.get('username'), password=request.POST.get('password'))
        if user:
            login(request, user)
            return redirect('dashboard')
        messages.error(request, 'Invalid username or password / نام کاربری یا رمز عبور اشتباه است')
    return render(request, 'login.html')

def logout_view(request):
    logout(request)
    return redirect('login')

def base_context(menu_name):
    return {'active_menu': menu_name, 'today_date': timezone.now().strftime('%b %d, %Y')}

@login_required
def dashboard_view(request):
    today = timezone.now().date()
    today_att = Attendance.objects.filter(date=today)
    rate = round((today_att.filter(status='Present').count() / today_att.count()) * 100) if today_att.exists() else 98
    recent_students = Student.objects.select_related('school_class').filter(is_active=True).order_by('-id')[:6]
    teachers_list = Teacher.objects.filter(is_active=True).order_by('-id')[:6]
    unpaid_records = FeePayment.objects.select_related('student', 'student__school_class').filter(amount_paid__lt=F('amount_due')).order_by('-id')[:6]
    paid_student_ids = FeePayment.objects.values_list('student_id', flat=True)
    never_paid_students = Student.objects.select_related('school_class').filter(is_active=True).exclude(id__in=paid_student_ids)[:6]
    ctx = base_context('dashboard')
    ctx.update({
        'total_students': Student.objects.filter(is_active=True).count(),
        'total_teachers': Teacher.objects.filter(is_active=True).count(),
        'total_classes': SchoolClass.objects.count(),
        'attendance_rate': rate,
        'recent_students': recent_students,
        'teachers_list': teachers_list,
        'unpaid_records': unpaid_records,
        'never_paid_students': never_paid_students,
        'recent_activities': ActivityLog.objects.all()[:5],
    })
    return render(request, 'dashboard.html', ctx)

@login_required
def classes_view(request):
    if request.method == 'POST':
        name = request.POST.get('name')
        section = request.POST.get('section', 'A')
        room = request.POST.get('room_number', '')
        fee = request.POST.get('monthly_fee', 1000)
        if name:
            SchoolClass.objects.create(name=name, section=section, room_number=room, monthly_fee=fee)
            ActivityLog.objects.create(message=f"New class added: {name} ({section})", icon_type='class')
            messages.success(request, "Class added successfully! / صنف با موفقیت ثبت شد.")
        return redirect('classes')
    ctx = base_context('classes')
    ctx['classes'] = SchoolClass.objects.all().order_by('-id')
    return render(request, 'classes.html', ctx)

@login_required
def delete_class(request, pk):
    get_object_or_404(SchoolClass, pk=pk).delete()
    messages.success(request, "Class deleted. / صنف حذف شد.")
    return redirect('classes')

@login_required
def students_view(request):
    edit_id = request.GET.get('edit')
    edit_student = get_object_or_404(Student, pk=edit_id) if edit_id else None
    if request.method == 'POST':
        st_pk = request.POST.get('student_pk')
        full_name = request.POST.get('full_name')
        class_id = request.POST.get('school_class')
        gender = request.POST.get('gender', 'Male')
        phone = request.POST.get('parent_phone', '')
        photo = request.FILES.get('photo')
        s_class = SchoolClass.objects.filter(id=class_id).first() if class_id else None
        if st_pk:
            st = get_object_or_404(Student, pk=st_pk)
            st.full_name, st.school_class, st.gender, st.parent_phone = full_name, s_class, gender, phone
            if photo: st.photo = photo
            st.save()
            ActivityLog.objects.create(message=f"Student updated: {full_name} ({st.student_id})", icon_type='student')
            messages.success(request, f"Student {full_name} updated! / معلومات شاگرد ویرایش شد.")
        else:
            next_num = (Student.objects.order_by('-id').first().id + 1) if Student.objects.exists() else 1
            sid = f"STU{next_num:03d}"
            Student.objects.create(student_id=sid, full_name=full_name, school_class=s_class, gender=gender, parent_phone=phone, photo=photo)
            ActivityLog.objects.create(message=f"New student registered: {full_name} ({sid})", icon_type='student')
            messages.success(request, f"Student {full_name} registered ({sid})! / شاگرد ثبت شد.")
        return redirect('students')
    q = request.GET.get('q', '')
    c_filter = request.GET.get('class_filter', '')
    students = Student.objects.select_related('school_class').all().order_by('-id')
    if q: students = students.filter(Q(full_name__icontains=q) | Q(student_id__icontains=q))
    if c_filter: students = students.filter(school_class_id=c_filter)
    ctx = base_context('students')
    ctx.update({'students': students, 'classes': SchoolClass.objects.all(), 'q': q, 'c_filter': c_filter, 'edit_student': edit_student})
    return render(request, 'students.html', ctx)

@login_required
def delete_student(request, pk):
    get_object_or_404(Student, pk=pk).delete()
    messages.success(request, "Student deleted. / شاگرد حذف شد.")
    return redirect('students')
@login_required
def teachers_view(request):
    edit_id = request.GET.get('edit')
    edit_teacher = get_object_or_404(Teacher, pk=edit_id) if edit_id else None
    if request.method == 'POST':
        tch_pk = request.POST.get('teacher_pk')
        full_name = request.POST.get('full_name')
        subject = request.POST.get('subject')
        phone = request.POST.get('phone')
        gender = request.POST.get('gender', 'Male')
        photo = request.FILES.get('photo')
        if tch_pk:
            tch = get_object_or_404(Teacher, pk=tch_pk)
            tch.full_name, tch.subject, tch.phone, tch.gender = full_name, subject, phone, gender
            if photo: tch.photo = photo
            tch.save()
            ActivityLog.objects.create(message=f"Teacher updated: {full_name} ({tch.teacher_id})", icon_type='teacher')
            messages.success(request, f"Teacher {full_name} updated! / معلومات استاد ویرایش شد.")
        else:
            next_num = (Teacher.objects.order_by('-id').first().id + 1) if Teacher.objects.exists() else 1
            tid = f"TCH{next_num:03d}"
            Teacher.objects.create(teacher_id=tid, full_name=full_name, subject=subject, phone=phone, gender=gender, photo=photo)
            ActivityLog.objects.create(message=f"New teacher added: {full_name} ({subject})", icon_type='teacher')
            messages.success(request, f"Teacher {full_name} added ({tid})! / استاد ثبت شد.")
        return redirect('teachers')
    q = request.GET.get('q', '')
    teachers = Teacher.objects.all().order_by('-id')
    if q: teachers = teachers.filter(Q(full_name__icontains=q) | Q(teacher_id__icontains=q) | Q(subject__icontains=q))
    ctx = base_context('teachers')
    ctx.update({'teachers': teachers, 'q': q, 'edit_teacher': edit_teacher})
    return render(request, 'teachers.html', ctx)

@login_required
def delete_teacher(request, pk):
    get_object_or_404(Teacher, pk=pk).delete()
    messages.success(request, "Teacher deleted. / استاد حذف شد.")
    return redirect('teachers')

@login_required
def attendance_view(request):
    classes = SchoolClass.objects.all()
    selected_class_id = request.GET.get('class_id') or request.POST.get('class_id')
    selected_date = request.GET.get('date') or request.POST.get('date') or timezone.now().strftime('%Y-%m-%d')
    students = Student.objects.filter(school_class_id=selected_class_id, is_active=True) if selected_class_id else []
    if request.method == 'POST' and selected_class_id:
        s_class = get_object_or_404(SchoolClass, id=selected_class_id)
        for st in students:
            status = request.POST.get(f'status_{st.id}', 'Present')
            Attendance.objects.update_or_create(student=st, date=selected_date, defaults={'school_class': s_class, 'status': status})
        ActivityLog.objects.create(message=f"Attendance saved for {s_class.name} ({selected_date})", icon_type='attendance')
        messages.success(request, "Attendance recorded successfully! / حاضری ثبت شد.")
        return redirect(f"/attendance/?class_id={selected_class_id}&date={selected_date}")
    existing_att = {a.student_id: a.status for a in Attendance.objects.filter(school_class_id=selected_class_id, date=selected_date)} if selected_class_id else {}
    student_rows = [{'student': st, 'status': existing_att.get(st.id, 'Present')} for st in students]
    ctx = base_context('attendance')
    ctx.update({'classes': classes, 'selected_class_id': str(selected_class_id or ''), 'selected_date': selected_date, 'student_rows': student_rows})
    return render(request, 'attendance.html', ctx)

@login_required
def fees_view(request):
    edit_id = request.GET.get('edit')
    edit_fee = get_object_or_404(FeePayment, pk=edit_id) if edit_id else None
    if request.method == 'POST':
        fee_pk = request.POST.get('fee_pk')
        student = get_object_or_404(Student, id=request.POST.get('student_id'))
        month = request.POST.get('month')
        due = Decimal(request.POST.get('amount_due', 0))
        paid = Decimal(request.POST.get('amount_paid', 0))
        status = 'Paid' if paid >= due else ('Partial' if paid > 0 else 'Unpaid')
        if fee_pk:
            fp = get_object_or_404(FeePayment, pk=fee_pk)
            fp.student, fp.month, fp.amount_due, fp.amount_paid, fp.status = student, month, due, paid, status
            fp.save()
            ActivityLog.objects.create(message=f"Fee updated: {student.full_name} ({paid} AFN)", icon_type='fee')
            messages.success(request, "Fee record updated! / پرداخت فیس ویرایش شد.")
        else:
            FeePayment.objects.create(student=student, month=month, amount_due=due, amount_paid=paid, status=status)
            ActivityLog.objects.create(message=f"Fee payment recorded: {student.full_name} ({paid} AFN)", icon_type='fee')
            messages.success(request, "Fee payment saved! / پرداخت فیس ثبت شد.")
        return redirect('fees')
    ctx = base_context('fees')
    ctx.update({'students': Student.objects.select_related('school_class').filter(is_active=True), 'payments': FeePayment.objects.select_related('student', 'student__school_class').all().order_by('-id'), 'edit_fee': edit_fee})
    return render(request, 'fees.html', ctx)

@login_required
def delete_fee(request, pk):
    get_object_or_404(FeePayment, pk=pk).delete()
    messages.success(request, "Fee record deleted. / رکورد فیس حذف شد.")
    return redirect('fees')

@login_required
def export_students_csv(request):
    response = HttpResponse(content_type='text/csv; charset=utf-8-sig')
    response['Content-Disposition'] = 'attachment; filename="students_list.csv"'
    writer = csv.writer(response)
    writer.writerow(['Student ID', 'Full Name', 'Class', 'Gender', 'Parent Phone'])
    for s in Student.objects.select_related('school_class').all():
        writer.writerow([s.student_id, s.full_name, str(s.school_class or '-'), s.gender, s.parent_phone])
    return response

@login_required
def export_fees_csv(request):
    response = HttpResponse(content_type='text/csv; charset=utf-8-sig')
    response['Content-Disposition'] = 'attachment; filename="fees_report.csv"'
    writer = csv.writer(response)
    writer.writerow(['Student ID', 'Student Name', 'Month', 'Amount Due', 'Amount Paid', 'Balance', 'Status', 'Date'])
    for p in FeePayment.objects.select_related('student').all():
        writer.writerow([p.student.student_id, p.student.full_name, p.month, p.amount_due, p.amount_paid, p.balance, p.status, p.payment_date])
    return response

@login_required
def grades_view(request):
    if request.method == 'POST':
        student = get_object_or_404(Student, id=request.POST.get('student_id'))
        subject = request.POST.get('subject')
        exam_type = request.POST.get('exam_type', 'Midterm')
        obtained = Decimal(request.POST.get('marks_obtained', 0))
        total = Decimal(request.POST.get('total_marks', 100))
        ExamResult.objects.create(student=student, subject=subject, exam_type=exam_type, marks_obtained=obtained, total_marks=total)
        ActivityLog.objects.create(message=f"Grade added: {student.full_name} - {subject} ({obtained}/{total})", icon_type='student')
        messages.success(request, "Exam result saved! / نمره امتحان ثبت شد.")
        return redirect('grades')
    ctx = base_context('grades')
    ctx.update({'students': Student.objects.select_related('school_class').filter(is_active=True), 'results': ExamResult.objects.select_related('student', 'student__school_class').all().order_by('-id')})
    return render(request, 'grades.html', ctx)

@login_required
def delete_grade(request, pk):
    get_object_or_404(ExamResult, pk=pk).delete()
    messages.success(request, "Exam result deleted. / نمره حذف شد.")
    return redirect('grades')

@login_required
def reports_view(request):
    total_due = FeePayment.objects.aggregate(Sum('amount_due'))['amount_due__sum'] or 0
    total_paid = FeePayment.objects.aggregate(Sum('amount_paid'))['amount_paid__sum'] or 0
    ctx = base_context('reports')
    ctx.update({'total_students': Student.objects.count(), 'total_teachers': Teacher.objects.count(), 'total_classes': SchoolClass.objects.count(), 'total_paid': total_paid, 'total_balance': total_due - total_paid, 'classes': SchoolClass.objects.all(), 'recent_payments': FeePayment.objects.select_related('student').all().order_by('-id')[:10]})
    return render(request, 'reports.html', ctx)
