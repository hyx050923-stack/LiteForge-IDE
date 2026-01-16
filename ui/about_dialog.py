from PySide6.QtWidgets import (QDialog, QVBoxLayout, QLabel, 
                               QDialogButtonBox)
from PySide6.QtCore import Qt

class AboutDialog(QDialog):
    """关于对话框"""
    def __init__(self, parent=None):
        super().__init__(parent)
        self.setWindowTitle("关于代码阅读器")
        self.setFixedSize(600, 500)
        self.setModal(True)
        
        layout = QVBoxLayout()
        
        # 标题
        title_label = QLabel("代码阅读器")
        title_label.setAlignment(Qt.AlignCenter)
        title_label.setStyleSheet("""
            QLabel {
                font-size: 26px;
                font-weight: bold;
                color: #2c3e50;
                margin: 20px;
            }
        """)
        layout.addWidget(title_label)
        
        # 版本信息
        version_label = QLabel("版本 1.4")
        version_label.setAlignment(Qt.AlignCenter)
        version_label.setStyleSheet("font-size: 22px; color: #7f8c8d;")
        layout.addWidget(version_label)
        
        # 描述
        desc_label = QLabel("一个支持C/C++代码阅读和编译的工具\n支持多种编码格式、主题切换和代码编译")
        desc_label.setAlignment(Qt.AlignCenter)
        desc_label.setStyleSheet("font-size: 18px; color: #555; margin: 20px;")
        layout.addWidget(desc_label)
        
        # 功能列表
        features_label = QLabel(
            "• 支持多种文本编码\n"
            "• 自定义字体大小\n"
            "• 主题切换\n"
            "• 行号显示\n"
            "• C/C++代码编译\n"
            "• 语法高亮\n"
            "· 代码查找"
        )
        features_label.setStyleSheet("font-size: 16px; color: #666; margin: 10px;")
        layout.addWidget(features_label)
        
        # 按钮
        button_box = QDialogButtonBox(QDialogButtonBox.Ok)
        button_box.accepted.connect(self.accept)
        button_box.setStyleSheet("""
            QPushButton {
                background-color: #3498db;
                color: white;
                border: none;
                padding: 8px 16px;
                border-radius: 4px;
                min-width: 80px;
            }
            QPushButton:hover {
                background-color: #2980b9;
            }
        """)
        layout.addWidget(button_box)
        
        self.setLayout(layout)