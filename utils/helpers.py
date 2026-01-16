import os
from PySide6.QtWidgets import QApplication
from PySide6.QtCore import QRect
from PySide6.QtGui import QFont

def center_window(window):
    """使窗口在屏幕上居中显示"""
    screen_geometry = QApplication.primaryScreen().availableGeometry()
    x = (screen_geometry.width() - window.width()) // 2
    y = (screen_geometry.height() - window.height()) // 2
    window.move(x, y)

def get_scaled_font(base_size, scale_factor, font_family="微软雅黑"):
    """获取缩放后的字体"""
    font = QFont(font_family, int(base_size * scale_factor))
    return font

def update_text_stats(text_area, stats_label):
    """更新文本统计信息"""
    text = text_area.toPlainText()
    char_count = len(text)
    line_count = text.count('\n') + 1 if text else 1
    stats_label.setText(f"字符: {char_count} | 行数: {line_count}")

def is_c_cpp_file(file_path):
    """检查是否为C/C++文件"""
    if not file_path:
        return False
    ext = os.path.splitext(file_path)[1].lower().lstrip('.')
    return ext in {'c', 'cpp', 'cc', 'cxx', 'h', 'hpp'}