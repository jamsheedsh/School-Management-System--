# 🏫 School Management System (سیستم مدیریت مکتب)

A comprehensive, trilingual web-based **School Management System** built with **Python & Django**. Designed for educational institutions to streamline student enrollment, teacher management, daily attendance, fee collection (AFN), exam grading, and automated reporting.

یک سیستم جامع و سه‌زبانه برای **مدیریت مکاتب و مراکز آموزشی** که با پایتون و فریم‌ورک جنگو توسعه یافته است. این سیستم از زبان‌های **انگلیسی، فارسی (دری) و پشتو** به همراه چیدمان راست‌به‌چپ (RTL) و چپ‌به‌راست (LTR) پشتیبانی می‌کند.

---

## ✨ Key Features | امکانات کلیدی

* 🌐 **Trilingual Support (پشتیبانی از ۳ زبان):** Instant switching between **English (LTR)**, **Dari/Persian (RTL)**, and **Pashto (RTL)**.
* 📊 **Interactive Dashboard (داشبورد مدیریتی):** Real-time overview of total students, teachers, classes, daily attendance rates, unpaid fees, and recent activity logs.
* 👨‍🎓 **Student & Teacher Management (مدیریت شاگردان و اساتید):** Full CRUD operations with auto-generated IDs (`STU001`, `TCH001`), profile photos, search, and class filtering.
* 📅 **Attendance Tracking (سیستم حاضری):** Daily class-wise attendance marking (`Present`, `Absent`, `Late`).
* 💰 **Fee & Financial Management (مدیریت فیس و مالی):** Track monthly fees in **AFN (افغانی)**, partial payments, remaining balances, and payment statuses (`Paid`, `Partial`, `Unpaid`).
* 📝 **Exams & Grading (امتحانات و نمرات):** Record Midterm and Final exam marks with automatic percentage and Pass/Fail calculation.
* 📑 **Reports & CSV Export (گزارش‌گیری و خروجی اکسل):** Printable financial summaries and one-click export to Excel (`.csv`) for students and fee records.

---

## 🛠️ Tech Stack | تکنولوژی‌های استفاده‌شده

* **Backend:** Python 3, Django
* **Frontend:** HTML5, CSS3, JavaScript (RTL/LTR Dynamic Support)
* **Database:** SQLite3 (Ready for PostgreSQL/MySQL)

---

## 🚀 Installation & Setup | راهنمای نصب و اجرا

Follow these steps to run the project locally on your computer:

1. **Clone the repository (دانلود پروژه):**
   ```bash
   git clone https://github.com
   cd SchoolSystem
   ```

2. **Create and activate a virtual environment (ساخت محیط مجازی):**
   ```bash
   python -m venv venv
   # On Windows:
   venv\Scripts\activate
   # On Mac/Linux:
   source venv/bin/activate
   ```

3. **Install dependencies (نصب کتابخانه‌ها):**
   ```bash
   pip install -r requirements.txt
   ```

4. **Run database migrations (ساخت دیتابیس):**
   ```bash
   python manage.py makemigrations
   python manage.py migrate
   ```

5. **Create an admin user (ساخت حساب مدیر سیستم):**
   ```bash
   python manage.py createsuperuser
   ```

6. **Start the server (اجرای پروژه):**
   ```bash
   python manage.py runserver
   ```
   Open your browser and go to: `http://127.0.0`

---

## 📸 Screenshots | تصاویر محیط برنامه
*(You can upload screenshots of your Login, Dashboard, and Fees pages here later)*

---

## 👤 Author | توسعه‌دهنده
Developed with ❤️ for modernizing school administration.
