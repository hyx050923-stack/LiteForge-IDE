from PySide6.QtWidgets import (QPushButton, QLabel, QComboBox, 
                               QTextEdit, QStatusBar, QToolBar)
from PySide6.QtGui import QFont, QTextCursor
from PySide6.QtCore import Qt

class CodeEditor(QTextEdit):
    """
    自定义代码编辑器
    功能：
    1. 完美支持多行块缩进/反缩进 (Tab / Shift+Tab)
    2. 自动保持选区，支持连续缩进操作
    3. 智能回车缩进
    """
    def __init__(self, parent=None):
        super().__init__(parent)
        self.tab_width_chars = 4

    def keyPressEvent(self, event):
        cursor = self.textCursor()
        
        # 获取按键状态
        is_tab = (event.key() == Qt.Key_Tab)
        is_backtab = (event.key() == Qt.Key_Backtab)
        is_shift_pressed = bool(event.modifiers() & Qt.ShiftModifier)

        # 判断意图
        # 缩进: 按下 Tab 且没有按 Shift
        should_indent = is_tab and not is_shift_pressed
        # 反缩进: 按下 Backtab (Shift+Tab) 或者 (Tab + Shift)
        should_unindent = is_backtab or (is_tab and is_shift_pressed)

        # --- 1. 处理块缩进/反缩进 ---
        if should_indent or should_unindent:
            # 触发条件：有选区 OR 是反缩进操作 (即使没选区，Shift+Tab也应该反缩进当前行)
            if cursor.hasSelection() or should_unindent:
                # 获取开始和结束的行号（Block Number）
                start_pos = cursor.selectionStart()
                end_pos = cursor.selectionEnd()
                
                # 计算涉及的起始行和结束行
                temp_cursor = QTextCursor(cursor)
                temp_cursor.setPosition(start_pos)
                start_block = temp_cursor.blockNumber()
                
                temp_cursor.setPosition(end_pos, QTextCursor.KeepAnchor)
                end_block = temp_cursor.blockNumber()
                
                # 如果选区刚好结束在下一行的开头，不处理下一行
                temp_cursor.setPosition(end_pos)
                if temp_cursor.atBlockStart() and end_block > start_block:
                    end_block -= 1

                # 开始批量编辑（撤销时作为一个整体）
                cursor.beginEditBlock()
                
                doc = self.document()
                
                # 遍历选中的每一行
                for i in range(start_block, end_block + 1):
                    block = doc.findBlockByNumber(i)
                    if not block.isValid(): continue
                    
                    line_cursor = QTextCursor(block)
                    line_cursor.movePosition(QTextCursor.StartOfBlock)
                    
                    if should_indent:
                        # 增加缩进：插入 \t
                        line_cursor.insertText("\t")
                    else:
                        # 减少缩进：删除行首的 \t 或 4个空格
                        # 选中前1个字符检查
                        line_cursor.movePosition(QTextCursor.NextCharacter, QTextCursor.KeepAnchor, 1)
                        if line_cursor.selectedText() == "\t":
                            line_cursor.removeSelectedText()
                        else:
                            # 检查是否是空格缩进
                            line_cursor.movePosition(QTextCursor.StartOfBlock)
                            line_cursor.movePosition(QTextCursor.NextCharacter, QTextCursor.KeepAnchor, 4)
                            if line_cursor.selectedText() == "    ":
                                line_cursor.removeSelectedText()
                            else:
                                # 处理不足4个空格的情况
                                line_cursor.movePosition(QTextCursor.StartOfBlock)
                                text = block.text()
                                space_count = 0
                                for char in text:
                                    if char == ' ': space_count += 1
                                    else: break
                                    if space_count == 4: break
                                
                                if space_count > 0:
                                    line_cursor.movePosition(QTextCursor.NextCharacter, QTextCursor.KeepAnchor, space_count)
                                    line_cursor.removeSelectedText()
                
                cursor.endEditBlock()
                
                # === 关键修复：恢复选区 ===
                # 缩进后文本长度变了，必须重新选中这些行，以便用户可以连续按 Tab
                new_cursor = QTextCursor(doc.findBlockByNumber(start_block))
                new_cursor.movePosition(QTextCursor.StartOfBlock)
                
                # 移动锚点到结束行的末尾
                end_block_obj = doc.findBlockByNumber(end_block)
                # 移动到该行的末尾
                new_cursor.setPosition(end_block_obj.position() + end_block_obj.length() - 1, QTextCursor.KeepAnchor)
                
                # 如果原来选区跨越多行，我们尽量保持全行选中的视觉效果
                if start_block != end_block:
                     # 选中最后一行的换行符，确保视觉连贯
                    new_cursor.movePosition(QTextCursor.NextCharacter, QTextCursor.KeepAnchor, 1)

                self.setTextCursor(new_cursor)
                
                return # 拦截默认事件

            # --- 普通 Tab 键 (插入制表符) ---
            if should_indent:
                self.insertPlainText("\t")
                return

        # --- 2. 处理回车 (智能自动缩进) ---
        if event.key() == Qt.Key_Return or event.key() == Qt.Key_Enter:
            cursor.select(QTextCursor.LineUnderCursor)
            line_text = cursor.selectedText()
            
            # 提取上一行的缩进
            indentation = ""
            for char in line_text:
                if char in ['\t', ' ']:
                    indentation += char
                else:
                    break
            
            # 智能缩进规则
            stripped_line = line_text.strip()
            if stripped_line and stripped_line[-1] in {':', '{', '['}:
                indentation += "\t"

            super().keyPressEvent(event)
            self.insertPlainText(indentation)
            return

        super().keyPressEvent(event)

# --- 以下是辅助函数 (保持不变) ---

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
    """创建文本区域 - 使用自定义的 CodeEditor"""
    text_area = CodeEditor(parent) 
    text_area.setFont(font)
    
    # 设置 Tab 在屏幕上显示的宽度 (看起来像4个空格那么宽，但实际只是一个 \t 字符)
    font_metrics = text_area.fontMetrics()
    text_area.setTabStopDistance(4 * font_metrics.horizontalAdvance(' '))
    
    if theme == "light":
        text_area.setStyleSheet("""
            QTextEdit {
                background-color: #ffffff;
                color: #000000;
                border: 1px solid #cccccc;
                border-radius: 4px;
                padding: 8px;
                selection-background-color: #3498db;
                font-family: 'Consolas', 'Monaco', 'Courier New', monospace;
            }
        """)
    else:
        text_area.setStyleSheet("""
            QTextEdit {
                background-color: #1e1e1e;
                color: #d4d4d4;
                border: 1px solid #555555;
                border-radius: 4px;
                padding: 8px;
                selection-background-color: #264f78;
                font-family: 'Consolas', 'Monaco', 'Courier New', monospace;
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