import os
from PySide6.QtWidgets import (QDialog, QVBoxLayout, QHBoxLayout, QLabel, 
                               QLineEdit, QPushButton, QCheckBox, QGroupBox,
                               QMessageBox, QTextEdit, QSizePolicy)
from PySide6.QtCore import Qt, QRegularExpression, QSize
from PySide6.QtGui import QKeySequence, QShortcut, QTextCursor, QPalette, QColor, QFont, QTextDocument

class FindReplaceDialog(QDialog):
    def __init__(self, parent=None, text_edit=None, scale_factor=1.0):
        super().__init__(parent)
        self.text_edit = text_edit
        self.scale_factor = scale_factor
        self.current_theme = "light"  # 添加当前主题记录
        self.setup_ui()
        self.setup_connections()
        
        # 设置对话框属性
        self.setWindowTitle("查找和替换")
        self.setFixedSize(self.scale_size(400, 300))
        self.setModal(False)  # 非模态对话框，可以同时编辑文本
        
    def scale_size(self, width, height):
        """根据缩放因子调整尺寸"""
        return QSize(int(width * self.scale_factor), int(height * self.scale_factor))
    
    def scale_font(self, base_size):
        """根据缩放因子调整字体大小"""
        return QFont("微软雅黑", int(base_size * self.scale_factor))
    
    def setup_ui(self):
        """设置UI"""
        layout = QVBoxLayout(self)
        layout.setContentsMargins(
            int(10 * self.scale_factor), 
            int(10 * self.scale_factor), 
            int(10 * self.scale_factor), 
            int(10 * self.scale_factor)
        )
        layout.setSpacing(int(5 * self.scale_factor))
        
        # 设置对话框字体
        dialog_font = self.scale_font(10)
        self.setFont(dialog_font)
        
        # 查找组
        find_group = QGroupBox("查找")
        find_group.setFont(dialog_font)
        find_layout = QVBoxLayout(find_group)
        find_layout.setSpacing(int(5 * self.scale_factor))
        
        # 查找输入行
        find_input_layout = QHBoxLayout()
        self.find_label = QLabel("查找:")
        self.find_label.setFont(dialog_font)
        self.find_input = QLineEdit()
        self.find_input.setFont(dialog_font)
        self.find_input.setPlaceholderText("输入要查找的文本...")
        self.find_input.setMinimumHeight(int(30 * self.scale_factor))
        find_input_layout.addWidget(self.find_label)
        find_input_layout.addWidget(self.find_input)
        find_layout.addLayout(find_input_layout)
        
        # 查找按钮行
        find_buttons_layout = QHBoxLayout()
        self.find_next_btn = QPushButton("查找下一个")
        self.find_next_btn.setFont(dialog_font)
        self.find_next_btn.setMinimumHeight(int(30 * self.scale_factor))
        self.find_prev_btn = QPushButton("查找上一个")
        self.find_prev_btn.setFont(dialog_font)
        self.find_prev_btn.setMinimumHeight(int(30 * self.scale_factor))
        find_buttons_layout.addWidget(self.find_next_btn)
        find_buttons_layout.addWidget(self.find_prev_btn)
        find_buttons_layout.addStretch()
        find_layout.addLayout(find_buttons_layout)
        
        layout.addWidget(find_group)
        
        # 替换组
        replace_group = QGroupBox("替换")
        replace_group.setFont(dialog_font)
        replace_layout = QVBoxLayout(replace_group)
        replace_layout.setSpacing(int(5 * self.scale_factor))
        
        # 替换输入行
        replace_input_layout = QHBoxLayout()
        self.replace_label = QLabel("替换为:")
        self.replace_label.setFont(dialog_font)
        self.replace_input = QLineEdit()
        self.replace_input.setFont(dialog_font)
        self.replace_input.setPlaceholderText("输入替换文本...")
        self.replace_input.setMinimumHeight(int(30 * self.scale_factor))
        replace_input_layout.addWidget(self.replace_label)
        replace_input_layout.addWidget(self.replace_input)
        replace_layout.addLayout(replace_input_layout)
        
        # 替换按钮行
        replace_buttons_layout = QHBoxLayout()
        self.replace_btn = QPushButton("替换")
        self.replace_btn.setFont(dialog_font)
        self.replace_btn.setMinimumHeight(int(30 * self.scale_factor))
        self.replace_all_btn = QPushButton("全部替换")
        self.replace_all_btn.setFont(dialog_font)
        self.replace_all_btn.setMinimumHeight(int(30 * self.scale_factor))
        replace_buttons_layout.addWidget(self.replace_btn)
        replace_buttons_layout.addWidget(self.replace_all_btn)
        replace_buttons_layout.addStretch()
        replace_layout.addLayout(replace_buttons_layout)
        
        layout.addWidget(replace_group)
        
        # 选项组
        options_group = QGroupBox("选项")
        options_group.setFont(dialog_font)
        options_layout = QHBoxLayout(options_group)
        options_layout.setSpacing(int(10 * self.scale_factor))
        
        self.case_sensitive_check = QCheckBox("区分大小写")
        self.case_sensitive_check.setFont(dialog_font)
        self.whole_words_check = QCheckBox("全字匹配")
        self.whole_words_check.setFont(dialog_font)
        self.regex_check = QCheckBox("正则表达式")
        self.regex_check.setFont(dialog_font)
        
        options_layout.addWidget(self.case_sensitive_check)
        options_layout.addWidget(self.whole_words_check)
        options_layout.addWidget(self.regex_check)
        options_layout.addStretch()
        
        layout.addWidget(options_group)
        
        # 关闭按钮
        close_layout = QHBoxLayout()
        close_layout.addStretch()
        self.close_btn = QPushButton("关闭")
        self.close_btn.setFont(dialog_font)
        self.close_btn.setMinimumHeight(int(30 * self.scale_factor))
        self.close_btn.setMinimumWidth(int(80 * self.scale_factor))
        close_layout.addWidget(self.close_btn)
        layout.addLayout(close_layout)
        
        # 设置样式
        self.apply_theme("light")
    
    def setup_connections(self):
        """设置信号连接"""
        self.find_next_btn.clicked.connect(self.find_next)
        self.find_prev_btn.clicked.connect(self.find_previous)
        self.replace_btn.clicked.connect(self.replace)
        self.replace_all_btn.clicked.connect(self.replace_all)
        self.close_btn.clicked.connect(self.close)
        
        # 快捷键
        self.find_shortcut = QShortcut(QKeySequence("Return"), self)
        self.find_shortcut.activated.connect(self.find_next)
        
        self.close_shortcut = QShortcut(QKeySequence("Escape"), self)
        self.close_shortcut.activated.connect(self.close)
    
    def apply_theme(self, theme):
        """应用主题"""
        self.current_theme = theme
        base_padding = int(5 * self.scale_factor)
        base_border_radius = int(3 * self.scale_factor)
        button_min_width = int(80 * self.scale_factor)
        
        if theme == "light":
            self.setStyleSheet(f"""
                QDialog {{
                    background-color: #f5f5f5;
                }}
                QGroupBox {{
                    font-weight: bold;
                    border: 1px solid #cccccc;
                    border-radius: {int(5 * self.scale_factor)}px;
                    margin-top: {int(10 * self.scale_factor)}px;
                    padding-top: {int(10 * self.scale_factor)}px;
                }}
                QGroupBox::title {{
                    subcontrol-origin: margin;
                    left: {int(10 * self.scale_factor)}px;
                    padding: 0 {int(5 * self.scale_factor)}px 0 {int(5 * self.scale_factor)}px;
                }}
                QLineEdit {{
                    padding: {base_padding}px;
                    border: 1px solid #cccccc;
                    border-radius: {base_border_radius}px;
                    background-color: white;
                }}
                QPushButton {{
                    background-color: #3498db;
                    color: white;
                    border: none;
                    padding: {int(6 * self.scale_factor)}px {int(12 * self.scale_factor)}px;
                    border-radius: {base_border_radius}px;
                    min-width: {button_min_width}px;
                }}
                QPushButton:hover {{
                    background-color: #2980b9;
                }}
                QCheckBox {{
                    spacing: {int(5 * self.scale_factor)}px;
                }}
                QCheckBox::indicator {{
                    width: {int(15 * self.scale_factor)}px;
                    height: {int(15 * self.scale_factor)}px;
                }}
            """)
        else:
            self.setStyleSheet(f"""
                QDialog {{
                    background-color: #2b2b2b;
                    color: #e0e0e0;
                }}
                QGroupBox {{
                    font-weight: bold;
                    border: 1px solid #555555;
                    border-radius: {int(5 * self.scale_factor)}px;
                    margin-top: {int(10 * self.scale_factor)}px;
                    padding-top: {int(10 * self.scale_factor)}px;
                    color: #e0e0e0;
                }}
                QGroupBox::title {{
                    subcontrol-origin: margin;
                    left: {int(10 * self.scale_factor)}px;
                    padding: 0 {int(5 * self.scale_factor)}px 0 {int(5 * self.scale_factor)}px;
                    color: #e0e0e0;
                }}
                QLineEdit {{
                    padding: {base_padding}px;
                    border: 1px solid #555555;
                    border-radius: {base_border_radius}px;
                    background-color: #1e1e1e;
                    color: #e0e0e0;
                }}
                QPushButton {{
                    background-color: #3498db;
                    color: white;
                    border: none;
                    padding: {int(6 * self.scale_factor)}px {int(12 * self.scale_factor)}px;
                    border-radius: {base_border_radius}px;
                    min-width: {button_min_width}px;
                }}
                QPushButton:hover {{
                    background-color: #2980b9;
                }}
                QCheckBox {{
                    spacing: {int(5 * self.scale_factor)}px;
                    color: #e0e0e0;
                }}
                QCheckBox::indicator {{
                    width: {int(15 * self.scale_factor)}px;
                    height: {int(15 * self.scale_factor)}px;
                }}
            """)
    
    def find_next(self):
        """查找下一个匹配项"""
        self.find_text(forward=True)
    
    def find_previous(self):
        """查找上一个匹配项"""
        self.find_text(forward=False)
    
    def find_text(self, forward=True):
        """查找文本"""
        if not self.text_edit:
            return
        
        search_text = self.find_input.text()
        if not search_text:
            QMessageBox.information(self, "提示", "请输入要查找的文本")
            self.find_input.setFocus()
            return
        
        # 获取当前光标位置
        cursor = self.text_edit.textCursor()
        
        if forward:
            # 向前查找
            # 设置查找选项
            flags = QTextDocument.FindFlag(0)
            if self.case_sensitive_check.isChecked():
                flags |= QTextDocument.FindCaseSensitively
            
            if self.whole_words_check.isChecked():
                flags |= QTextDocument.FindWholeWords
            
            # 执行查找
            found = self.text_edit.find(search_text, flags)
            
            if not found:
                # 如果没找到，从开头重新查找
                cursor.movePosition(QTextCursor.Start)
                self.text_edit.setTextCursor(cursor)
                found = self.text_edit.find(search_text, flags)
                
                if found:
                    QMessageBox.information(self, "提示", "已到达文档末尾，从开头继续查找")
                else:
                    QMessageBox.information(self, "提示", f"未找到 '{search_text}'")
        else:
            # 向后查找
            # 设置查找选项
            flags = QTextDocument.FindFlag(0)
            if self.case_sensitive_check.isChecked():
                flags |= QTextDocument.FindCaseSensitively
            
            if self.whole_words_check.isChecked():
                flags |= QTextDocument.FindWholeWords
            
            # 添加向后查找标志
            flags |= QTextDocument.FindBackward
            
            # 获取当前光标位置
            cursor = self.text_edit.textCursor()
            current_position = cursor.position()
            
            # 如果当前有选中文本，我们需要从选中文本的开始位置开始查找
            if cursor.hasSelection():
                current_position = cursor.selectionStart()
            
            # 创建新的光标用于查找
            new_cursor = self.text_edit.textCursor()
            new_cursor.setPosition(current_position)
            
            # 执行向后查找
            found = self.text_edit.find(search_text, flags)
            
            if not found:
                # 如果没找到，从末尾重新查找
                cursor.movePosition(QTextCursor.End)
                self.text_edit.setTextCursor(cursor)
                found = self.text_edit.find(search_text, flags)
                
                if found:
                    QMessageBox.information(self, "提示", "已到达文档开头，从末尾继续查找")
                else:
                    QMessageBox.information(self, "提示", f"未找到 '{search_text}'")
    
    def replace(self):
        """替换当前匹配项"""
        if not self.text_edit:
            return
        
        search_text = self.find_input.text()
        replace_text = self.replace_input.text()
        
        if not search_text:
            QMessageBox.information(self, "提示", "请输入要查找的文本")
            self.find_input.setFocus()
            return
        
        cursor = self.text_edit.textCursor()
        if cursor.hasSelection() and cursor.selectedText() == search_text:
            # 替换选中的文本
            cursor.insertText(replace_text)
        
        # 查找下一个
        self.find_next()
    
    def replace_all(self):
        """替换所有匹配项"""
        if not self.text_edit:
            return
        
        search_text = self.find_input.text()
        replace_text = self.replace_input.text()
        
        if not search_text:
            QMessageBox.information(self, "提示", "请输入要查找的文本")
            self.find_input.setFocus()
            return
        
        # 获取文档内容
        document = self.text_edit.document()
        cursor = QTextCursor(document)
        
        # 设置查找选项
        options = QTextDocument.FindFlag(0)
        if self.case_sensitive_check.isChecked():
            options |= QTextDocument.FindCaseSensitively
        
        if self.whole_words_check.isChecked():
            options |= QTextDocument.FindWholeWords
        
        # 统计替换次数
        replace_count = 0
        
        # 移动到文档开头
        cursor.movePosition(QTextCursor.Start)
        self.text_edit.setTextCursor(cursor)
        
        # 查找并替换所有匹配项
        while True:
            cursor = document.find(search_text, cursor, options)
            if cursor.isNull():
                break
            
            cursor.insertText(replace_text)
            replace_count += 1
        
        if replace_count > 0:
            QMessageBox.information(self, "完成", f"已替换 {replace_count} 个匹配项")
        else:
            QMessageBox.information(self, "提示", f"未找到 '{search_text}'")
    
    def showEvent(self, event):
        """显示事件"""
        super().showEvent(event)
        self.find_input.setFocus()
        
        # 如果有选中的文本，自动填充到查找框
        if self.text_edit:
            cursor = self.text_edit.textCursor()
            if cursor.hasSelection():
                selected_text = cursor.selectedText()
                self.find_input.setText(selected_text)
    
    def set_theme(self, theme):
        """设置主题"""
        self.apply_theme(theme)
    
    def update_scale(self, scale_factor):
        """更新缩放因子"""
        if self.scale_factor != scale_factor:
            self.scale_factor = scale_factor
            
            # 更新字体
            dialog_font = self.scale_font(10)
            self.setFont(dialog_font)
            
            # 更新所有子控件的字体
            for widget in self.findChildren((QLabel, QLineEdit, QPushButton, QCheckBox, QGroupBox)):
                widget.setFont(dialog_font)
            
            # 更新控件尺寸
            self.find_input.setMinimumHeight(int(30 * self.scale_factor))
            self.replace_input.setMinimumHeight(int(30 * self.scale_factor))
            self.find_next_btn.setMinimumHeight(int(30 * self.scale_factor))
            self.find_prev_btn.setMinimumHeight(int(30 * self.scale_factor))
            self.replace_btn.setMinimumHeight(int(30 * self.scale_factor))
            self.replace_all_btn.setMinimumHeight(int(30 * self.scale_factor))
            self.close_btn.setMinimumHeight(int(30 * self.scale_factor))
            self.close_btn.setMinimumWidth(int(80 * self.scale_factor))
            
            # 更新布局边距和间距
            layout = self.layout()
            if layout:
                layout.setContentsMargins(
                    int(10 * self.scale_factor), 
                    int(10 * self.scale_factor), 
                    int(10 * self.scale_factor), 
                    int(10 * self.scale_factor)
                )
                layout.setSpacing(int(5 * self.scale_factor))
            
            # 重新应用样式表
            self.apply_theme(self.current_theme)
            
            # 更新对话框大小
            self.setFixedSize(self.scale_size(400, 300))