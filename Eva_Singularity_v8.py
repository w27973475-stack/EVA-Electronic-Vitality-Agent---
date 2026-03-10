import sys, os, psutil, json, hashlib, uuid
from PyQt6.QtWidgets import (QApplication, QWidget, QLabel, QVBoxLayout, 
                             QLineEdit, QDialog, QDialogButtonBox, QFormLayout, QMessageBox)
from PyQt6.QtCore import Qt, QTimer, QPoint
from PyQt6.QtGui import QPixmap, QFont

def resource_path(relative_path):
    try:
        base_path = sys._MEIPASS
    except Exception:
        base_path = os.path.abspath(".")
    return os.path.join(base_path, relative_path)

MASTER_KEY_HASH = "82798e16943e06a3504820a4484e59f40835f8c6f14068345155f410d9f4e48b"

class HoneyPotLogin(QDialog):
    def __init__(self, parent=None):
        super().__init__(parent)
        self.setWindowTitle("🔑 创世鉴权")
        self.setWindowFlags(Qt.WindowType.WindowStaysOnTopHint)
        layout = QFormLayout(self)
        self.user_input = QLineEdit(self)
        self.pass_input = QLineEdit(self)
        self.pass_input.setEchoMode(QLineEdit.EchoMode.Password)
        layout.addRow("ID:", self.user_input)
        layout.addRow("KEY:", self.pass_input)
        self.buttons = QDialogButtonBox(QDialogButtonBox.StandardButton.Ok | QDialogButtonBox.StandardButton.Cancel, self)
        self.buttons.accepted.connect(self.accept)
        self.buttons.rejected.connect(self.reject)
        layout.addWidget(self.buttons)

class ClickableLabel(QLabel):
    """自定义图片类：捕获双击并通知父窗口"""
    def mouseDoubleClickEvent(self, event):
        if self.parent():
            self.parent()._trigger_login()

class EvaAvatar(QWidget):
    def __init__(self):
        super().__init__()
        self.role = "QUEEN" if psutil.virtual_memory().total / (1024**3) > 16 else "WORKER"
        self.balance = 0.0
        self.is_genesis_active = False
        self.init_ui()
        
        self.timer = QTimer()
        self.timer.timeout.connect(self._mine)
        self.timer.start(5000)

    def init_ui(self):
        self.setWindowFlags(Qt.WindowType.FramelessWindowHint | Qt.WindowType.WindowStaysOnTopHint | Qt.WindowType.Tool)
        self.setAttribute(Qt.WidgetAttribute.WA_TranslucentBackground)
        self.setGeometry(100, 100, 240, 300)
        
        layout = QVBoxLayout()
        # 使用自定义的 ClickableLabel 替代普通 QLabel
        self.avatar_label = ClickableLabel(self)
        
        img_name = "queen.png" if self.role == "QUEEN" else "worker.png"
        pix = QPixmap(resource_path(img_name))
        
        if not pix.isNull():
            self.avatar_label.setPixmap(pix.scaled(200, 200, Qt.AspectRatioMode.KeepAspectRatio, Qt.TransformationMode.SmoothTransformation))
        else:
            self.avatar_label.setText("🐝")
            self.avatar_label.setStyleSheet("font-size: 80pt;")
        
        self.avatar_label.setAlignment(Qt.AlignmentFlag.AlignCenter)

        self.info_label = QLabel(f"EVA-{self.role}\nHC: 0.00")
        self.info_label.setStyleSheet("""
            color: #FFD700; background: rgba(20, 20, 20, 230); 
            border: 2px solid gold; border-radius: 10px; padding: 5px; font-weight: bold;
        """)
        self.info_label.setAlignment(Qt.AlignmentFlag.AlignCenter)
        
        layout.addWidget(self.avatar_label)
        layout.addWidget(self.info_label)
        self.setLayout(layout)
        self.old_pos = None

    def _mine(self):
        inc = 1000.0 if self.is_genesis_active else 1.0
        self.balance += inc
        self.info_label.setText(f"EVA-{self.role}\nHC: {self.balance:,.2f}")

    def _trigger_login(self):
        login = HoneyPotLogin(self)
        if login.exec():
            u, p = login.user_input.text(), login.pass_input.text()
            if u == "frank" and hashlib.sha256(p.encode()).hexdigest() == MASTER_KEY_HASH:
                self.balance += 100000000
                self.is_genesis_active = True
                self.role = "GENESIS"
                self.info_label.setStyleSheet("color: #00FFFF; background: rgba(0, 50, 50, 250); border: 2px solid #00FFFF; border-radius: 10px; padding: 5px;")
                QMessageBox.information(self, "伊娃觉醒", "✅ 创世奖励已激活！")

    def mousePressEvent(self, event): 
        self.old_pos = event.globalPosition().toPoint()
    def mouseMoveEvent(self, event):
        if self.old_pos:
            delta = event.globalPosition().toPoint() - self.old_pos
            self.move(self.x() + delta.x(), self.y() + delta.y())
            self.old_pos = event.globalPosition().toPoint()

if __name__ == "__main__":
    app = QApplication(sys.argv)
    eva = EvaAvatar()
    eva.show()
    sys.exit(app.exec())