"""
PersianKeyFix Pro - Instant English <-> Persian Keyboard Layout Converter
Author: Hamid-Tanha
"""

import sys
import os
import time
import threading
import winreg
import keyboard
import pyperclip

from PyQt6.QtWidgets import (
    QApplication, QMainWindow, QWidget, QVBoxLayout, QHBoxLayout,
    QLabel, QPushButton, QComboBox, QCheckBox, QTextEdit,
    QSystemTrayIcon, QMenu, QFrame
)
from PyQt6.QtCore import Qt, pyqtSignal, QObject
from PyQt6.QtGui import QIcon, QPixmap, QPainter, QColor, QFont, QAction

APP_NAME = "PersianKeyFix"

# نقشه دقیق کیبورد استاندارد فارسی ویندوز
EN_TO_FA = {
    'q': 'ض', 'w': 'ص', 'e': 'ث', 'r': 'ق', 't': 'ف', 'y': 'غ', 'u': 'ع', 'i': 'ه', 'o': 'خ', 'p': 'ح', '[': 'ج', ']': 'چ',
    'a': 'ش', 's': 'س', 'd': 'ی', 'f': 'ب', 'g': 'ل', 'h': 'ا', 'j': 'ت', 'k': 'ن', 'l': 'م', ';': 'ک', "'": 'گ', '\\': 'پ',
    'z': 'ظ', 'x': 'ط', 'c': 'ز', 'v': 'ر', 'b': 'ذ', 'n': 'د', 'm': 'ئ', ',': 'و',
    'H': 'آ', 'C': 'ژ', 'M': 'ء', 'V': 'ؤ', 'N': 'أ', 'B': 'إ',
    '?': '؟'
}

FA_TO_EN = {v: k for k, v in EN_TO_FA.items()}
FA_TO_EN['ي'] = 'd'
FA_TO_EN['ك'] = ';'


def detect_and_convert(text: str) -> str:
    en_count = sum(1 for ch in text if 'a' <= ch.lower() <= 'z')
    fa_count = sum(1 for ch in text if '\u0600' <= ch <= '\u06FF')

    if en_count >= fa_count:
        result = []
        for ch in text:
            if ch in EN_TO_FA:
                result.append(EN_TO_FA[ch])
            elif ch.lower() in EN_TO_FA:
                result.append(EN_TO_FA[ch.lower()])
            else:
                result.append(ch)
        return ''.join(result)
    else:
        return ''.join(FA_TO_EN.get(ch, ch) for ch in text)


def create_app_icon() -> QIcon:
    """ساخت آیکون گرافیکی اختصاصی بدون نیاز به فایل عکس خارجی"""
    pixmap = QPixmap(64, 64)
    pixmap.fill(Qt.GlobalColor.transparent)
    painter = QPainter(pixmap)
    painter.setRenderHint(QPainter.RenderHint.Antialiasing)

    painter.setBrush(QColor("#0EA5E9"))
    painter.setPen(Qt.PenStyle.NoPen)
    painter.drawRoundedRect(4, 4, 56, 56, 14, 14)

    painter.setPen(QColor("#FFFFFF"))
    painter.setFont(QFont("Segoe UI", 22, QFont.Weight.Bold))
    painter.drawText(pixmap.rect(), Qt.AlignmentFlag.AlignCenter, "FA")
    painter.end()
    return QIcon(pixmap)


def is_in_startup() -> bool:
    try:
        key = winreg.OpenKey(
            winreg.HKEY_CURRENT_USER,
            r"Software\Microsoft\Windows\CurrentVersion\Run",
            0, winreg.KEY_READ
        )
        winreg.QueryValueEx(key, APP_NAME)
        winreg.CloseKey(key)
        return True
    except FileNotFoundError:
        return False


def set_startup(enable: bool):
    key = winreg.OpenKey(
        winreg.HKEY_CURRENT_USER,
        r"Software\Microsoft\Windows\CurrentVersion\Run",
        0, winreg.KEY_SET_VALUE
    )
    if enable:
        exe_path = sys.executable if getattr(sys, 'frozen', False) else f'"{sys.executable}" "{os.path.abspath(__file__)}"'
        winreg.SetValueEx(key, APP_NAME, 0, winreg.REG_SZ, exe_path)
    else:
        try:
            winreg.DeleteValue(key, APP_NAME)
        except FileNotFoundError:
            pass
    winreg.CloseKey(key)


class ConverterWorker(QObject):
    converted_signal = pyqtSignal(str, str)

    def __init__(self):
        super().__init__()
        self.lock = threading.Lock()
        self.last_trigger = 0.0
        self.enabled = True
        self.current_hotkey = "f10"
        self.hotkey_handle = None
        self.register_hotkey(self.current_hotkey)

    def register_hotkey(self, hotkey_name: str):
        if self.hotkey_handle is not None:
            try:
                keyboard.remove_hotkey(self.hotkey_handle)
            except Exception:
                pass
        self.current_hotkey = hotkey_name
        # trigger_on_release=True باعث می‌شود با Ctrl+C تداخل نکند و دوبار نزند
        self.hotkey_handle = keyboard.add_hotkey(
            hotkey_name,
            self.trigger_conversion,
            trigger_on_release=True
        )

    def trigger_conversion(self):
        if not self.enabled:
            return

        now = time.monotonic()
        if now - self.last_trigger < 0.35:
            return
        self.last_trigger = now

        if not self.lock.acquire(blocking=False):
            return

        threading.Thread(target=self._run_fast_convert, daemon=True).start()

    def _run_fast_convert(self):
        try:
            old_clipboard = pyperclip.paste()
            pyperclip.copy("")

            keyboard.send('ctrl+c')

            # خواندن سریع کلیپ‌بورد بدون معطلی اضافه
            selected_text = ""
            for _ in range(15):
                time.sleep(0.01)
                selected_text = pyperclip.paste()
                if selected_text:
                    break

            if not selected_text:
                pyperclip.copy(old_clipboard)
                return

            converted = detect_and_convert(selected_text)
            pyperclip.copy(converted)
            keyboard.send('ctrl+v')

            self.converted_signal.emit(selected_text, converted)

            time.sleep(0.06)
            pyperclip.copy(old_clipboard)
        finally:
            self.lock.release()


class MainWindow(QMainWindow):
    def __init__(self):
        super().__init__()
        self.icon = create_app_icon()
        self.setWindowTitle("PersianKeyFix Pro")
        self.setWindowIcon(self.icon)
        self.setFixedSize(440, 480)
        self.convert_count = 0

        self.worker = ConverterWorker()
        self.worker.converted_signal.connect(self.on_text_converted)

        self.init_ui()
        self.init_tray()
        self.apply_styles()

    def init_ui(self):
        central = QWidget()
        self.setCentralWidget(central)
        layout = QVBoxLayout(central)
        layout.setContentsMargins(20, 20, 20, 16)
        layout.setSpacing(14)

        # هدر
        header_layout = QHBoxLayout()
        title_box = QVBoxLayout()
        title = QLabel("PersianKeyFix")
        title.setObjectName("TitleLabel")
        subtitle = QLabel("تبدیل فوری متن انگلیسی ↔ فارسی با یک کلید")
        subtitle.setObjectName("SubLabel")
        title_box.addWidget(title)
        title_box.addWidget(subtitle)

        self.status_badge = QLabel("● فعال")
        self.status_badge.setObjectName("StatusActive")
        header_layout.addLayout(title_box)
        header_layout.addStretch()
        header_layout.addWidget(self.status_badge)
        layout.addLayout(header_layout)

        # کارت تنظیمات
        card = QFrame()
        card.setObjectName("Card")
        card_layout = QVBoxLayout(card)
        card_layout.setContentsMargins(16, 16, 16, 16)
        card_layout.setSpacing(12)

        # انتخاب کلید میانبر
        hk_row = QHBoxLayout()
        hk_label = QLabel("کلید میانبر تبدیل:")
        self.hk_combo = QComboBox()
        self.hk_combo.addItems(["f10", "f9", "f8", "pause", "ctrl+shift+x"])
        self.hk_combo.currentTextChanged.connect(self.change_hotkey)
        hk_row.addWidget(hk_label)
        hk_row.addStretch()
        hk_row.addWidget(self.hk_combo)
        card_layout.addLayout(hk_row)

        # اجرای خودکار با ویندوز
        self.startup_cb = QCheckBox("اجرای خودکار هنگام روشن شدن ویندوز")
        self.startup_cb.setChecked(is_in_startup())
        self.startup_cb.stateChanged.connect(self.toggle_startup)
        card_layout.addWidget(self.startup_cb)

        # دکمه فعال/غیرفعال
        self.toggle_btn = QPushButton("توقف موقت (Pause)")
        self.toggle_btn.setObjectName("ToggleBtn")
        self.toggle_btn.clicked.connect(self.toggle_active)
        card_layout.addWidget(self.toggle_btn)

        layout.addWidget(card)

        # کادر تست سریع
        test_label = QLabel("کادر تست سریع (اینجا بنویس sghl، انتخاب کن و F10 بزن):")
        test_label.setObjectName("SmallLabel")
        self.test_box = QTextEdit()
        self.test_box.setPlaceholderText("مثال: sghl o,fd?  -->  انتخاب کن و F10 بزن...")
        self.test_box.setFixedHeight(90)
        layout.addWidget(test_label)
        layout.addWidget(self.test_box)

        # آمار و فوتر
        footer_layout = QHBoxLayout()
        self.stats_label = QLabel("تعداد تبدیل‌ها: 0")
        self.stats_label.setObjectName("SmallLabel")
        credit_label = QLabel("Developed by Hamid-Tanha")
        credit_label.setObjectName("CreditLabel")
        footer_layout.addWidget(self.stats_label)
        footer_layout.addStretch()
        footer_layout.addWidget(credit_label)
        layout.addLayout(footer_layout)

    def init_tray(self):
        self.tray_icon = QSystemTrayIcon(self.icon, self)
        self.tray_icon.setToolTip("PersianKeyFix - فعال")

        tray_menu = QMenu()
        show_action = QAction("نمایش پنجره", self)
        show_action.triggered.connect(self.show_window)
        quit_action = QAction("خروج کامل", self)
        quit_action.triggered.connect(self.quit_app)

        tray_menu.addAction(show_action)
        tray_menu.addSeparator()
        tray_menu.addAction(quit_action)

        self.tray_icon.setContextMenu(tray_menu)
        self.tray_icon.activated.connect(self.on_tray_clicked)
        self.tray_icon.show()

    def apply_styles(self):
        self.setStyleSheet("""
            QMainWindow { background-color: #0F172A; }
            QLabel { color: #F8FAFC; font-family: 'Segoe UI', Tahoma; font-size: 13px; }
            #TitleLabel { font-size: 22px; font-weight: bold; color: #38BDF8; }
            #SubLabel { font-size: 12px; color: #94A3B8; }
            #SmallLabel { font-size: 11px; color: #94A3B8; }
            #CreditLabel { font-size: 11px; color: #38BDF8; font-weight: bold; }
            #StatusActive {
                background-color: #064E3B; color: #34D399;
                padding: 4px 10px; border-radius: 10px; font-weight: bold; font-size: 12px;
            }
            #StatusPaused {
                background-color: #7F1D1D; color: #F87171;
                padding: 4px 10px; border-radius: 10px; font-weight: bold; font-size: 12px;
            }
            #Card {
                background-color: #1E293B; border: 1px solid #334155; border-radius: 12px;
            }
            QComboBox {
                background-color: #0F172A; color: #F8FAFC; border: 1px solid #475569;
                border-radius: 6px; padding: 5px 12px; min-width: 110px;
            }
            QCheckBox { color: #E2E8F0; spacing: 8px; }
            QPushButton#ToggleBtn {
                background-color: #0284C7; color: white; border: none;
                border-radius: 8px; padding: 10px; font-weight: bold; font-size: 13px;
            }
            QPushButton#ToggleBtn:hover { background-color: #0369A1; }
            QTextEdit {
                background-color: #1E293B; color: #F8FAFC; border: 1px solid #334155;
                border-radius: 8px; padding: 8px; font-size: 13px;
            }
        """)

    def change_hotkey(self, new_key: str):
        self.worker.register_hotkey(new_key)

    def toggle_startup(self, state):
        set_startup(state == Qt.CheckState.Checked.value)

    def toggle_active(self):
        self.worker.enabled = not self.worker.enabled
        if self.worker.enabled:
            self.status_badge.setText("● فعال")
            self.status_badge.setObjectName("StatusActive")
            self.toggle_btn.setText("توقف موقت (Pause)")
        else:
            self.status_badge.setText("● متوقف")
            self.status_badge.setObjectName("StatusPaused")
            self.toggle_btn.setText("فعال‌سازی مجدد (Resume)")
        self.status_badge.style().unpolish(self.status_badge)
        self.status_badge.style().polish(self.status_badge)

    def on_text_converted(self, original: str, converted: str):
        self.convert_count += 1
        self.stats_label.setText(f"تعداد تبدیل‌ها: {self.convert_count}")

    def show_window(self):
        self.showNormal()
        self.activateWindow()

    def on_tray_clicked(self, reason):
        if reason == QSystemTrayIcon.ActivationReason.Trigger:
            self.show_window()

    def closeEvent(self, event):
        # با زدن دکمه ضربدر، برنامه بسته نمی‌شود و به کنار ساعت می‌رود
        event.ignore()
        self.hide()
        self.tray_icon.showMessage(
            APP_NAME,
            "برنامه همچنان در پس‌زمینه فعال است.",
            QSystemTrayIcon.MessageIcon.Information,
            2000
        )

    def quit_app(self):
        self.tray_icon.hide()
        QApplication.quit()


if __name__ == "__main__":
    app = QApplication(sys.argv)
    app.setQuitOnLastWindowClosed(False)
    window = MainWindow()
    window.show()
    sys.exit(app.exec())