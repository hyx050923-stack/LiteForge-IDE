import re
from PySide6.QtWidgets import (QPushButton, QLabel, QComboBox, 
                               QTextEdit, QStatusBar, QToolBar, QCompleter)
from PySide6.QtGui import QFont, QTextCursor, QAction
from PySide6.QtCore import Qt, QStringListModel, QRect

# --- 定义常用关键字列表 (静态库) ---
KEYWORDS = [
    "int", "float", "double", "char", "void", "bool", "auto", "const", 
    "class", "struct", "enum", "union", "template", "typename", "namespace",
    "if", "else", "for", "while", "do", "switch", "case", "default", "break", 
    "continue", "return", "goto", "try", "catch", "throw", "new", "delete",
    "public", "protected", "private", "virtual", "override", "final", "friend",
    "static", "inline", "extern", "volatile", "mutable", "register", "explicit",
    "true", "false", "nullptr", "this", "sizeof", "alignof", "decltype",
    "include", "define", "ifdef", "ifndef", "endif", "pragma",
    "std", "vector", "string", "map", "set", "list", "iostream", "algorithm",
    "printf", "scanf", "cout", "cin", "endl", "cerr", "main"
]

class CodeEditor(QTextEdit):
    """
    自定义代码编辑器 (支持自定义变量补全版)
    """
    def __init__(self, parent=None):
        super().__init__(parent)
        self.tab_width_chars = 4
        self._completer = None
        self.setup_completer()

    def setup_completer(self):
        """配置补全器"""
        # 初始只使用 KEYWORDS，后续会动态更新
        self._completer = QCompleter(KEYWORDS, self)
        self._completer.setWidget(self)
        self._completer.setCompletionMode(QCompleter.PopupCompletion)
        self._completer.setCaseSensitivity(Qt.CaseInsensitive)
        
        # 样式优化
        popup = self._completer.popup()
        popup.setFont(QFont("Consolas", 14))
        popup.setStyleSheet("""
            QListView {
                background-color: #252526;
                color: #cccccc;
                selection-background-color: #094771;
                selection-color: #ffffff;
                border: 1px solid #454545;
            }
            QListView::item {
                height: 25px;
                padding: 2px;
            }
        """)
        
        self._completer.activated.connect(self.insert_completion)

    def update_dynamic_keywords(self):
        """
        核心功能：动态扫描文档，提取自定义变量、函数、类名
        """
        # 1. 获取当前文档全部文本
        text = self.toPlainText()
        
        # 2. 使用正则提取标识符 (以字母或下划线开头，包含字母数字下划线)
        # 限制长度至少为 2，避免单个字母(如 i, j)污染列表
        dynamic_words = set(re.findall(r'\b[a-zA-Z_]\w+\b', text))
        
        # 3. 与内置关键字合并
        all_words = list(dynamic_words.union(set(KEYWORDS)))
        
        # 4. 排序 (让列表看起来有序)
        all_words.sort()
        
        # 5. 更新 Completer 的数据模型
        # 注意：setModel 直接设置新列表
        self._completer.model().setStringList(all_words)

    def insert_completion(self, completion):
        """插入补全词"""
        if self._completer.widget() != self:
            return
        
        tc = self.textCursor()
        # 智能替换：选中光标下的当前单词并替换
        tc.movePosition(QTextCursor.Left, QTextCursor.KeepAnchor)
        if tc.selectedText() == ".":
             pass
        else:
             tc.select(QTextCursor.WordUnderCursor)
             
        tc.insertText(completion)
        self.setTextCursor(tc)

    def text_under_cursor(self):
        """获取光标下的单词"""
        tc = self.textCursor()
        tc.select(QTextCursor.WordUnderCursor)
        return tc.selectedText()

    def focusInEvent(self, event):
        if self._completer:
            self._completer.setWidget(self)
        super().focusInEvent(event)

    def keyPressEvent(self, event):
        # 1. 补全列表交互 (Tab/Enter 上屏)
        if self._completer and self._completer.popup().isVisible():
            if event.key() in (Qt.Key_Enter, Qt.Key_Return, Qt.Key_Escape, Qt.Key_Tab, Qt.Key_Backtab):
                event.ignore() 
                if event.key() in (Qt.Key_Tab, Qt.Key_Enter, Qt.Key_Return):
                    self.insert_completion(self._completer.currentCompletion())
                    self._completer.popup().hide()
                    return 
                if event.key() == Qt.Key_Escape:
                    self._completer.popup().hide()
                    return
            
        super().keyPressEvent(event)

        # 2. 实时触发补全
        is_shortcut = (event.modifiers() & Qt.ControlModifier) or (event.modifiers() & Qt.AltModifier)
        if not is_shortcut:
            completion_prefix = self.text_under_cursor()
            
            if completion_prefix != self._completer.completionPrefix():
                # --- 关键修改：在设置前缀前，先刷新动态词库 ---
                # 这样你刚写的变量 my_variable 就会被加入到列表里
                self.update_dynamic_keywords()
                
                self._completer.setCompletionPrefix(completion_prefix)
                self._completer.popup().setCurrentIndex(self._completer.completionModel().index(0, 0))

            # 只有当输入了至少 1 个字符时才弹出
            if completion_prefix and len(completion_prefix) >= 1:
                cr = self.cursorRect()
                cr.setWidth(self._completer.popup().sizeHintForColumn(0) + 
                            self._completer.popup().verticalScrollBar().sizeHint().width())
                self._completer.complete(cr)
            else:
                self._completer.popup().hide()

        # 3. 处理纯缩进 Tab (当没有补全框时)
        if event.key() == Qt.Key_Tab and not self._completer.popup().isVisible():
             cursor = self.textCursor()
             if cursor.hasSelection():
                 self.handle_block_indent(cursor, True)
                 return
             else:
                 self.insertPlainText("\t")
                 return
                 
        # 4. 处理反缩进
        if event.key() == Qt.Key_Backtab:
             cursor = self.textCursor()
             self.handle_block_indent(cursor, False)
             return

    def handle_block_indent(self, cursor, is_indent):
        """处理块缩进辅助函数"""
        start_pos = cursor.selectionStart()
        end_pos = cursor.selectionEnd()
        temp_cursor = QTextCursor(cursor)
        temp_cursor.setPosition(start_pos)
        start_block = temp_cursor.blockNumber()
        temp_cursor.setPosition(end_pos, QTextCursor.KeepAnchor)
        end_block = temp_cursor.blockNumber()
        
        temp_cursor.setPosition(end_pos)
        if temp_cursor.atBlockStart() and end_block > start_block:
            end_block -= 1

        cursor.beginEditBlock()
        doc = self.document()
        for i in range(start_block, end_block + 1):
            block = doc.findBlockByNumber(i)
            if not block.isValid(): continue
            line_cursor = QTextCursor(block)
            line_cursor.movePosition(QTextCursor.StartOfBlock)
            
            if is_indent:
                line_cursor.insertPlainText("\t")
            else:
                line_cursor.movePosition(QTextCursor.NextCharacter, QTextCursor.KeepAnchor, 1)
                if line_cursor.selectedText() == "\t":
                    line_cursor.removeSelectedText()
                else:
                    line_cursor.movePosition(QTextCursor.StartOfBlock)
                    line_cursor.movePosition(QTextCursor.NextCharacter, QTextCursor.KeepAnchor, 4)
                    if line_cursor.selectedText() == "    ":
                        line_cursor.removeSelectedText()
                    # (混合空格简单处理)
                    elif line_cursor.selectedText().startswith(" "):
                         line_cursor.removeSelectedText() 
        cursor.endEditBlock()
        
        # 恢复选区
        new_cursor = QTextCursor(doc.findBlockByNumber(start_block))
        new_cursor.movePosition(QTextCursor.StartOfBlock)
        end_block_obj = doc.findBlockByNumber(end_block)
        new_cursor.setPosition(end_block_obj.position() + end_block_obj.length() - 1, QTextCursor.KeepAnchor)
        if start_block != end_block:
             new_cursor.movePosition(QTextCursor.NextCharacter, QTextCursor.KeepAnchor, 1)
        self.setTextCursor(new_cursor)

# --- 辅助函数保持不变 ---
def create_tool_button(text, font, style_sheet=None):
    button = QPushButton(text)
    button.setFont(font)
    return button

def create_status_bar(parent, font):
    return QStatusBar(parent)

def create_tool_bar(parent, font):
    toolbar = QToolBar(parent)
    toolbar.setFont(font)
    toolbar.setMovable(False)
    return toolbar

def create_text_area(parent, font, theme="light"):
    text_area = CodeEditor(parent)
    text_area.setFont(font)
    font_metrics = text_area.fontMetrics()
    text_area.setTabStopDistance(4 * font_metrics.horizontalAdvance(' '))
    
    if theme == "light":
         text_area.setStyleSheet("QTextEdit { background-color: #ffffff; color: #000000; border: 1px solid #cccccc; border-radius: 4px; padding: 8px; font-family: 'Consolas', monospace; }")
    else:
         text_area.setStyleSheet("QTextEdit { background-color: #1e1e1e; color: #d4d4d4; border: 1px solid #555555; border-radius: 4px; padding: 8px; selection-background-color: #264f78; font-family: 'Consolas', monospace; }")
    return text_area

def create_output_area(parent, font, theme="light"):
    output_area = QTextEdit(parent)
    output_area.setReadOnly(True)
    output_area.setFont(font)
    if theme == "light":
        output_area.setStyleSheet("QTextEdit { background-color: #f8f9fa; color: #2c3e50; border: 1px solid #bdc3c7; border-radius: 3px; padding: 8px; }")
    else:
        output_area.setStyleSheet("QTextEdit { background-color: #1e1e1e; color: #e0e0e0; border: 1px solid #555555; border-radius: 3px; padding: 8px; }")
    return output_area