# ⌨️ PersianKeyFix Pro

تبدیل فوری و هوشمند متن‌های اشتباه‌تایپ‌شده (**انگلیسی ↔ فارسی**) با فشردن یک کلید میانبر در ویندوز (مشابه LangOver و ببخشید، با رابط کاربری مدرن و سرعت بالا).

Instant **English ↔ Persian** keyboard layout converter for Windows with a modern dark UI, System Tray support, and zero-lag conversion.

---

## ✨ ویژگی‌ها (Features)
- ⚡ **تبدیل فوق‌سریع و هوشمند:** تشخیص خودکار زبان متن انتخاب‌شده (تبدیل `sghl` به `سلام` و برعکس).
- ⌨️ **کلید میانبر قابل تغییر:** پشتیبانی از `F10`, `F9`, `F8`, `Pause`, `Ctrl+Shift+X`.
- 🌙 **رابط کاربری مدرن (Dark UI):** ساخته شده با PyQt6 همراه با کادر تست سریع و شمارنده تبدیل‌ها.
- 🔔 **اجرا در پس‌زمینه (System Tray):** با بستن پنجره کنار ساعت ویندوز می‌ماند و مزاحم کارتان نمی‌شود.
- 🚀 **اجرای خودکار با ویندوز (Startup):** قابلیت فعال‌سازی اجرا همزمان با روشن شدن سیستم.
- 📋 **حفظ کلیپ‌بورد:** پس از تبدیل، متن قبلی کپی‌شده در کلیپ‌بورد شما را برمی‌گرداند.

---

## 📥 روش اول: دانلود نسخه آماده بدون نصب (پیشنهادی)
اگر پایتون روی سیستم ندارید، نیازی به نصب هیچ برنامه‌ای نیست:
1. وارد بخش **[Releases](https://github.com/ahrimansec/En2Fa-KeyFix/releases)** در همین صفحه شوید.
2. فایل **`PersianKeyFix.exe`** را دانلود کنید.
3. فایل را اجرا کنید (پنجره برنامه باز می‌شود و می‌توانید گزینه اجرای خودکار با ویندوز را تیک بزنید).
4. در هر برنامه‌ای (تلگرام، مرورگر، ورد و...) متن اشتباه‌تایپ‌شده را انتخاب کنید و کلید **`F10`** را بزنید.

---

## 🛠️ روش دوم: اجرا از طریق سورس‌کد (برای توسعه‌دهندگان)

### پیش‌نیازها
- Windows 10 / 11
- Python 3.10+

### مراحل نصب و اجرا
```bash
# کلون کردن پروژه
git clone [https://github.com/ahrimansec/En2Fa-KeyFix.git](https://github.com/ahrimansec/En2Fa-KeyFix.git)
cd PersianKeyFix

# نصب کتابخانه‌های مورد نیاز
python -m pip install -r requirements.txt

# اجرای برنامه
python main.py
```

### ساخت فایل اجرایی (`.exe`)
```bash
python -m PyInstaller --onefile --noconsole --name PersianKeyFix main.py
```
فایل خروجی داخل پوشه `dist/PersianKeyFix.exe` ساخته می‌شود.

---

## 👨‍💻 توسعه‌دهنده (Author)
ساخته شده توسط **Hamid-Tanha**  
GitHub: [@orghamid1](https://github.com/orghamid1)
