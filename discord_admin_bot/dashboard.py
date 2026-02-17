# dashboard.py
import sys
import json
import os
from datetime import datetime
from PyQt5.QtWidgets import (QApplication, QMainWindow, QWidget, QVBoxLayout, QHBoxLayout,
                             QLabel, QPushButton, QStackedWidget, QListWidget, QListWidgetItem,
                             QTableWidget, QTableWidgetItem, QHeaderView, QComboBox, QLineEdit,
                             QTextEdit, QMessageBox, QSplitter, QFrame, QSizePolicy, QSpacerItem,
                             QCheckBox, QSpinBox, QTabWidget, QGridLayout, QProgressBar, QSlider)
from PyQt5.QtCore import Qt, QTimer, QPropertyAnimation, QEasingCurve, QRect, pyqtSignal, QThread
from PyQt5.QtGui import QFont, QColor, QPalette, QLinearGradient, QBrush, QIcon, QPixmap
import matplotlib.pyplot as plt
from matplotlib.backends.backend_qt5agg import FigureCanvasQTAgg as FigureCanvas
from matplotlib.figure import Figure

# استيراد دوال قاعدة البيانات (تأكد من وجود database.py في نفس المسار)
try:
    from database import get_guild_settings, update_guild_settings, get_warnings, add_warning, remove_warning
    from database import get_mutes, add_mute, remove_mute
except ImportError:
    # إذا لم يكن database.py موجودًا، نستخدم دوال وهمية للاختبار
    print("⚠️ لم يتم العثور على database.py، سيتم استخدام بيانات وهمية للعرض.")
    def get_guild_settings(guild_id):
        return {"log_channel": 123456789, "prefix": "!"}
    def update_guild_settings(guild_id, **kwargs):
        pass
    def get_warnings(guild_id, user_id):
        return [{"id": 1, "mod_id": 123, "reason": "اختبار", "timestamp": "2026-02-16"}]
    def add_warning(guild_id, user_id, mod_id, reason):
        return 1
    def remove_warning(guild_id, user_id, warn_id):
        return True

# ==============================
#   نافذة Dashboard الرئيسية
# ==============================
class Dashboard(QMainWindow):
    def __init__(self):
        super().__init__()
        self.setWindowTitle("لوحة تحكم البوت الإداري - Admin Bot Dashboard")
        self.setGeometry(100, 100, 1300, 800)
        self.setMinimumSize(1000, 600)
        self.setStyleSheet(self.get_main_style())

        # بيانات وهمية للعرض (يمكن استبدالها ببيانات حقيقية من البوت)
        self.guild_id = 123456789  # مثال، يمكن اختيار السيرفر من قائمة
        self.init_ui()

        # مؤقت لتحديث البيانات كل 5 ثوان (محاكاة实时)
        self.timer = QTimer()
        self.timer.timeout.connect(self.refresh_data)
        self.timer.start(5000)

    def get_main_style(self):
        return """
        QMainWindow {
            background-color: #2b2b2b;
        }
        QLabel {
            color: #ffffff;
            font-size: 14px;
        }
        QPushButton {
            background-color: #3c3f41;
            color: white;
            border: 1px solid #555;
            border-radius: 5px;
            padding: 8px 15px;
            font-size: 14px;
            font-weight: bold;
        }
        QPushButton:hover {
            background-color: #4e5254;
            border-color: #777;
        }
        QPushButton:pressed {
            background-color: #2d2f30;
        }
        QListWidget, QTableWidget, QTextEdit, QLineEdit, QComboBox, QSpinBox {
            background-color: #3c3f41;
            color: white;
            border: 1px solid #555;
            border-radius: 3px;
            padding: 5px;
            font-size: 13px;
        }
        QListWidget::item:selected, QTableWidget::item:selected {
            background-color: #4a6a8a;
        }
        QHeaderView::section {
            background-color: #2d2f30;
            color: white;
            padding: 5px;
            border: 1px solid #555;
        }
        QTabWidget::pane {
            border: 1px solid #555;
            background-color: #3c3f41;
        }
        QTabBar::tab {
            background-color: #2d2f30;
            color: white;
            padding: 8px 15px;
            margin-right: 2px;
            border-top-left-radius: 5px;
            border-top-right-radius: 5px;
        }
        QTabBar::tab:selected {
            background-color: #4e5254;
        }
        QProgressBar {
            border: 1px solid #555;
            border-radius: 3px;
            text-align: center;
            color: white;
        }
        QProgressBar::chunk {
            background-color: #4a8a6a;
            border-radius: 3px;
        }
        """

    def init_ui(self):
        # widget مركزي
        central_widget = QWidget()
        self.setCentralWidget(central_widget)
        main_layout = QHBoxLayout(central_widget)
        main_layout.setContentsMargins(0, 0, 0, 0)
        main_layout.setSpacing(0)

        # =============== الشريط الجانبي (Sidebar) ===============
        sidebar = QFrame()
        sidebar.setFixedWidth(80)
        sidebar.setStyleSheet("background-color: #1e1e1e; border-right: 1px solid #333;")
        sidebar_layout = QVBoxLayout(sidebar)
        sidebar_layout.setAlignment(Qt.AlignTop)
        sidebar_layout.setSpacing(10)

        # أيقونات (نصوص بدلاً من الصور)
        icons = [
            ("🏠", "الرئيسية"),
            ("⚙️", "الإعدادات"),
            ("📋", "السجلات"),
            ("⚠️", "التحذيرات"),
            ("👥", "الأعضاء"),
            ("📊", "الإحصائيات")
        ]
        self.nav_buttons = []
        for icon, tooltip in icons:
            btn = QPushButton(icon)
            btn.setToolTip(tooltip)
            btn.setFixedSize(60, 60)
            btn.setStyleSheet("""
                QPushButton {
                    background-color: transparent;
                    color: #aaa;
                    font-size: 24px;
                    border: none;
                }
                QPushButton:hover {
                    color: white;
                    background-color: #333;
                    border-radius: 10px;
                }
                QPushButton:checked {
                    color: #4a8aff;
                    background-color: #333;
                    border-left: 3px solid #4a8aff;
                }
            """)
            btn.setCheckable(True)
            sidebar_layout.addWidget(btn)
            self.nav_buttons.append(btn)

        sidebar_layout.addStretch()

        # =============== المحتوى الرئيسي (Stacked Widget) ===============
        self.content_stack = QStackedWidget()
        self.content_stack.setStyleSheet("background-color: #2b2b2b;")

        # إنشاء الصفحات
        self.home_page = self.create_home_page()
        self.settings_page = self.create_settings_page()
        self.logs_page = self.create_logs_page()
        self.warnings_page = self.create_warnings_page()
        self.members_page = self.create_members_page()
        self.stats_page = self.create_stats_page()

        self.content_stack.addWidget(self.home_page)      # index 0
        self.content_stack.addWidget(self.settings_page)  # index 1
        self.content_stack.addWidget(self.logs_page)      # index 2
        self.content_stack.addWidget(self.warnings_page)  # index 3
        self.content_stack.addWidget(self.members_page)   # index 4
        self.content_stack.addWidget(self.stats_page)     # index 5

        # ربط الأزرار بالصفحات
        self.nav_buttons[0].clicked.connect(lambda: self.switch_page(0))
        self.nav_buttons[1].clicked.connect(lambda: self.switch_page(1))
        self.nav_buttons[2].clicked.connect(lambda: self.switch_page(2))
        self.nav_buttons[3].clicked.connect(lambda: self.switch_page(3))
        self.nav_buttons[4].clicked.connect(lambda: self.switch_page(4))
        self.nav_buttons[5].clicked.connect(lambda: self.switch_page(5))

        # تفعيل الصفحة الرئيسية مبدئياً
        self.nav_buttons[0].setChecked(True)

        # إضافة sidebar والمحتوى إلى main_layout
        main_layout.addWidget(sidebar)
        main_layout.addWidget(self.content_stack)

    def switch_page(self, index):
        """تبديل الصفحة مع تأثير حركة بسيط"""
        self.content_stack.setCurrentIndex(index)
        # تحديث حالة الأزرار
        for i, btn in enumerate(self.nav_buttons):
            btn.setChecked(i == index)

    # ======================== صفحات الواجهة ========================

    def create_home_page(self):
        """الصفحة الرئيسية - عرض إحصائيات سريعة"""
        page = QWidget()
        layout = QVBoxLayout(page)

        # عنوان
        title = QLabel("🏠 الرئيسية")
        title.setStyleSheet("font-size: 28px; font-weight: bold; color: #4a8aff; padding: 20px;")
        layout.addWidget(title)

        # إطار الإحصائيات
        stats_frame = QFrame()
        stats_frame.setStyleSheet("background-color: #3c3f41; border-radius: 10px; padding: 15px;")
        stats_layout = QHBoxLayout(stats_frame)

        # بطاقات إحصائية
        self.stat_cards = []
        card_data = [
            ("🖥️ السيرفرات", "3", "#4a8aff"),
            ("👥 الأعضاء", "1,234", "#8aff4a"),
            ("⚠️ التحذيرات", "12", "#ff4a4a"),
            ("🔇 المكتومين", "2", "#ffaa4a"),
        ]
        for label, value, color in card_data:
            card = self.create_stat_card(label, value, color)
            stats_layout.addWidget(card)
            self.stat_cards.append((card, label, value))

        layout.addWidget(stats_frame)

        # نشاط حديث (آخر الأحداث)
        activity_title = QLabel("📋 آخر الأحداث")
        activity_title.setStyleSheet("font-size: 20px; font-weight: bold; color: white; margin-top: 20px;")
        layout.addWidget(activity_title)

        self.activity_list = QListWidget()
        self.activity_list.setStyleSheet("background-color: #3c3f41; border-radius: 5px; padding: 10px;")
        self.activity_list.addItems([
            "✅ تم تحميل البوت في السيرفر 'أصدقاء'",
            "⚠️ تم تحذير العضو @user بسبب مخالفة",
            "🔇 تم كتم العضو @member لمدة 10 دقائق",
            "📝 تم مسح 5 رسائل في #general",
        ])
        layout.addWidget(self.activity_list)

        return page

    def create_stat_card(self, label, value, color):
        """إنشاء بطاقة إحصائية"""
        card = QFrame()
        card.setStyleSheet(f"""
            background-color: #2b2b2b;
            border-left: 5px solid {color};
            border-radius: 8px;
            padding: 10px;
        """)
        card.setFixedSize(180, 100)
        layout = QVBoxLayout(card)
        title = QLabel(label)
        title.setStyleSheet("font-size: 16px; color: #aaa;")
        value_label = QLabel(value)
        value_label.setStyleSheet(f"font-size: 28px; font-weight: bold; color: {color};")
        layout.addWidget(title)
        layout.addWidget(value_label)
        layout.addStretch()
        return card

    def create_settings_page(self):
        """صفحة إعدادات البوت"""
        page = QWidget()
        layout = QVBoxLayout(page)

        title = QLabel("⚙️ الإعدادات")
        title.setStyleSheet("font-size: 28px; font-weight: bold; color: #4a8aff; padding: 20px;")
        layout.addWidget(title)

        # إطار الإعدادات
        settings_frame = QFrame()
        settings_frame.setStyleSheet("background-color: #3c3f41; border-radius: 10px; padding: 20px;")
        settings_layout = QGridLayout(settings_frame)

        # قناة السجلات
        settings_layout.addWidget(QLabel("قناة السجلات:"), 0, 0)
        self.log_channel_combo = QComboBox()
        self.log_channel_combo.addItems(["general", "logs", "admin"])  # مثال
        settings_layout.addWidget(self.log_channel_combo, 0, 1)

        # بادئة الأوامر
        settings_layout.addWidget(QLabel("بادئة الأوامر:"), 1, 0)
        self.prefix_edit = QLineEdit("!")
        settings_layout.addWidget(self.prefix_edit, 1, 1)

        # تفعيل الترحيب
        self.welcome_check = QCheckBox("تفعيل رسالة الترحيب")
        self.welcome_check.setChecked(True)
        settings_layout.addWidget(self.welcome_check, 2, 0, 1, 2)

        # قناة الترحيب
        settings_layout.addWidget(QLabel("قناة الترحيب:"), 3, 0)
        self.welcome_channel_combo = QComboBox()
        self.welcome_channel_combo.addItems(["welcome", "general"])
        settings_layout.addWidget(self.welcome_channel_combo, 3, 1)

        # زر الحفظ
        save_btn = QPushButton("💾 حفظ الإعدادات")
        save_btn.clicked.connect(self.save_settings)
        settings_layout.addWidget(save_btn, 4, 0, 1, 2)

        layout.addWidget(settings_frame)
        layout.addStretch()

        return page

    def save_settings(self):
        """حفظ الإعدادات إلى قاعدة البيانات"""
        # هنا يمكن كتابة كود حفظ الإعدادات باستخدام database.py
        QMessageBox.information(self, "نجاح", "تم حفظ الإعدادات بنجاح!")

    def create_logs_page(self):
        """صفحة عرض السجلات"""
        page = QWidget()
        layout = QVBoxLayout(page)

        title = QLabel("📋 السجلات")
        title.setStyleSheet("font-size: 28px; font-weight: bold; color: #4a8aff; padding: 20px;")
        layout.addWidget(title)

        # جدول السجلات
        self.logs_table = QTableWidget()
        self.logs_table.setColumnCount(4)
        self.logs_table.setHorizontalHeaderLabels(["الوقت", "النوع", "المستخدم", "التفاصيل"])
        self.logs_table.horizontalHeader().setSectionResizeMode(QHeaderView.Stretch)

        # بيانات تجريبية
        logs_data = [
            ("2026-02-16 12:30", "⚠️ تحذير", "@user1", "مخالفة قوانين"),
            ("2026-02-16 12:25", "🔇 كتم", "@user2", "مدة 10 دقائق"),
            ("2026-02-16 12:20", "👋 دخول", "@user3", "انضم إلى السيرفر"),
        ]
        self.logs_table.setRowCount(len(logs_data))
        for i, row in enumerate(logs_data):
            for j, val in enumerate(row):
                self.logs_table.setItem(i, j, QTableWidgetItem(val))

        layout.addWidget(self.logs_table)

        return page

    def create_warnings_page(self):
        """صفحة إدارة التحذيرات"""
        page = QWidget()
        layout = QVBoxLayout(page)

        title = QLabel("⚠️ التحذيرات")
        title.setStyleSheet("font-size: 28px; font-weight: bold; color: #4a8aff; padding: 20px;")
        layout.addWidget(title)

        # اختيار العضو
        user_select_layout = QHBoxLayout()
        user_select_layout.addWidget(QLabel("العضو:"))
        self.user_combo = QComboBox()
        self.user_combo.addItems(["@user1", "@user2", "@user3"])
        user_select_layout.addWidget(self.user_combo)
        user_select_layout.addStretch()
        layout.addLayout(user_select_layout)

        # جدول التحذيرات
        self.warnings_table = QTableWidget()
        self.warnings_table.setColumnCount(4)
        self.warnings_table.setHorizontalHeaderLabels(["رقم", "السبب", "بواسطة", "التاريخ"])
        self.warnings_table.horizontalHeader().setSectionResizeMode(QHeaderView.Stretch)

        # تحديث عند تغيير العضو
        self.user_combo.currentIndexChanged.connect(self.load_warnings)
        self.load_warnings()

        layout.addWidget(self.warnings_table)

        # إضافة تحذير جديد
        add_frame = QFrame()
        add_frame.setStyleSheet("background-color: #3c3f41; border-radius: 5px; padding: 10px;")
        add_layout = QHBoxLayout(add_frame)
        add_layout.addWidget(QLabel("سبب جديد:"))
        self.new_reason = QLineEdit()
        add_layout.addWidget(self.new_reason)
        add_btn = QPushButton("➕ إضافة تحذير")
        add_btn.clicked.connect(self.add_warning)
        add_layout.addWidget(add_btn)
        layout.addWidget(add_frame)

        return page

    def load_warnings(self):
        """تحميل تحذيرات العضو المحدد"""
        user = self.user_combo.currentText()
        # هنا يتم جلب البيانات الحقيقية من database.py
        warnings = get_warnings(self.guild_id, user)  # نفترض أن user هو ID حقيقي
        self.warnings_table.setRowCount(len(warnings))
        for i, w in enumerate(warnings):
            self.warnings_table.setItem(i, 0, QTableWidgetItem(str(w['id'])))
            self.warnings_table.setItem(i, 1, QTableWidgetItem(w['reason']))
            self.warnings_table.setItem(i, 2, QTableWidgetItem(str(w['mod_id'])))
            self.warnings_table.setItem(i, 3, QTableWidgetItem(w['timestamp'][:10]))

    def add_warning(self):
        """إضافة تحذير جديد"""
        reason = self.new_reason.text().strip()
        if not reason:
            QMessageBox.warning(self, "خطأ", "الرجاء إدخال سبب التحذير.")
            return
        # هنا يتم إضافة التحذير باستخدام database.py
        QMessageBox.information(self, "نجاح", f"تم إضافة التحذير: {reason}")
        self.new_reason.clear()
        self.load_warnings()  # تحديث الجدول

    def create_members_page(self):
        """صفحة إدارة الأعضاء"""
        page = QWidget()
        layout = QVBoxLayout(page)

        title = QLabel("👥 الأعضاء")
        title.setStyleSheet("font-size: 28px; font-weight: bold; color: #4a8aff; padding: 20px;")
        layout.addWidget(title)

        # قائمة الأعضاء مع إجراءات
        self.members_list = QListWidget()
        members = ["@user1", "@user2", "@user3", "@user4"]
        for m in members:
            item = QListWidgetItem(m)
            self.members_list.addItem(item)
        layout.addWidget(self.members_list)

        # أزرار الإجراءات
        actions_layout = QHBoxLayout()
        kick_btn = QPushButton("👢 طرد")
        ban_btn = QPushButton("🔨 حظر")
        mute_btn = QPushButton("🔇 كتم")
        unmute_btn = QPushButton("🔊 إلغاء كتم")
        for btn in [kick_btn, ban_btn, mute_btn, unmute_btn]:
            btn.setFixedHeight(40)
            actions_layout.addWidget(btn)

        # ربط الأزرار بوظائف (يمكن تنفيذها لاحقاً)
        kick_btn.clicked.connect(lambda: self.act_on_member("طرد"))
        ban_btn.clicked.connect(lambda: self.act_on_member("حظر"))
        mute_btn.clicked.connect(lambda: self.act_on_member("كتم"))
        unmute_btn.clicked.connect(lambda: self.act_on_member("إلغاء كتم"))

        layout.addLayout(actions_layout)

        return page

    def act_on_member(self, action):
        """تنفيذ إجراء على العضو المحدد"""
        selected = self.members_list.currentItem()
        if not selected:
            QMessageBox.warning(self, "تحذير", "الرجاء تحديد عضو أولاً.")
            return
        member = selected.text()
        QMessageBox.information(self, "تم", f"تم تنفيذ {action} على {member}.")

    def create_stats_page(self):
        """صفحة إحصائيات متقدمة مع رسوم بيانية"""
        page = QWidget()
        layout = QVBoxLayout(page)

        title = QLabel("📊 إحصائيات متقدمة")
        title.setStyleSheet("font-size: 28px; font-weight: bold; color: #4a8aff; padding: 20px;")
        layout.addWidget(title)

        # إنشاء رسم بياني باستخدام matplotlib
        figure = Figure(figsize=(8, 4), dpi=100, facecolor='#2b2b2b')
        canvas = FigureCanvas(figure)
        ax = figure.add_subplot(111)
        ax.set_facecolor('#3c3f41')
        ax.tick_params(colors='white')
        ax.spines['bottom'].set_color('white')
        ax.spines['left'].set_color('white')
        ax.xaxis.label.set_color('white')
        ax.yaxis.label.set_color('white')
        ax.title.set_color('white')

        # بيانات تجريبية
        days = ['السبت', 'الأحد', 'الإثنين', 'الثلاثاء', 'الأربعاء', 'الخميس', 'الجمعة']
        messages = [120, 150, 180, 90, 200, 170, 210]
        ax.bar(days, messages, color='#4a8aff')
        ax.set_title('عدد الرسائل خلال الأسبوع')
        ax.set_xlabel('اليوم')
        ax.set_ylabel('عدد الرسائل')

        layout.addWidget(canvas)

        # إحصائيات إضافية
        stats_frame = QFrame()
        stats_frame.setStyleSheet("background-color: #3c3f41; border-radius: 10px; padding: 10px;")
        stats_layout = QHBoxLayout(stats_frame)
        stats_layout.addWidget(QLabel("إجمالي الرسائل: 1,230"))
        stats_layout.addWidget(QLabel("إجمالي الأعضاء: 1,234"))
        stats_layout.addWidget(QLabel("أكثر قناة نشاطاً: #general"))
        layout.addWidget(stats_frame)

        return page

    def refresh_data(self):
        """تحديث البيانات بشكل دوري"""
        # هنا يمكن تحديث الإحصائيات والأحداث
        # مثال: تحديث قيمة إحدى البطاقات
        pass


# ==============================
#   تشغيل التطبيق
# ==============================
if __name__ == "__main__":
    app = QApplication(sys.argv)
    app.setStyle('Fusion')  # مظهر عصري
    window = Dashboard()
    window.show()
    sys.exit(app.exec_())