from PySide6.QtWidgets import (QPushButton, QLabel, QComboBox, 
                               QTextEdit, QStatusBar, QToolBar)
from PySide6.QtGui import QFont

def create_tool_button(text, font, style_sheet=None):
    """创建工具栏按钮"""
    button = QPushButton(text)
    button.setFont(font)
    base_style = """
        QPushButton {
            background-color: #3498db;
            color: white;
            border: none;
            padding: 8px 12px;
            border-radius: 4px;
            min-width: 60px;
            font-weight: bold;
        }
        QPushButton:hover {
            background-color: #2980b9;
        }
        QPushButton:pressed {
            background-color: #21618c;
        }
        QPushButton:disabled {
            background-color: #bdc3c7;
            color: #7f8c8d;
        }
    """
    button.setStyleSheet(style_sheet or base_style)
    return button

def create_status_bar(parent, font):
    """创建状态栏"""
    statusbar = QStatusBar(parent)
    statusbar.setFont(font)
    return statusbar

def create_tool_bar(parent, font):
    """创建工具栏"""
    toolbar = QToolBar(parent)
    toolbar.setFont(font)
    toolbar.setMovable(False)
    return toolbar

def create_text_area(parent, font, theme="light"):
    """创建文本区域"""
    text_area = QTextEdit(parent)
    text_area.setFont(font)
    
    if theme == "light":
        text_area.setStyleSheet("""
            QTextEdit {
                background-color: #ffffff;
                color: #000000;
                border: 1px solid #cccccc;
                border-radius: 4px;
                padding: 8px;
                selection-background-color: #3498db;
                font-family: 'Courier New', monospace;
            }
        """)
    else:
        text_area.setStyleSheet("""
            QTextEdit {
                background-color: #1e1e1e;
                color: #e0e0e0;
                border: 1px solid #555555;
                border-radius: 4px;
                padding: 8px;
                selection-background-color: #3498db;
                font-family: 'Courier New', monospace;
            }
        """)
    
    return text_area

def create_output_area(parent, font, theme="light"):
    """创建输出区域"""
    output_area = QTextEdit(parent)
    output_area.setReadOnly(True)
    output_area.setFont(font)
    
    if theme == "light":
        output_area.setStyleSheet("""
            QTextEdit {
                background-color: #f8f9fa;
                color: #2c3e50;
                border: 1px solid #bdc3c7;
                border-radius: 3px;
                padding: 8px;
            }
        """)
    else:
        output_area.setStyleSheet("""
            QTextEdit {
                background-color: #1e1e1e;
                color: #e0e0e0;
                border: 1px solid #555555;
                border-radius: 3px;
                padding: 8px;
            }
        """)
    
    return output_area