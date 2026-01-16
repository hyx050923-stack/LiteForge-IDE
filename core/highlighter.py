import os
import re
from PySide6.QtCore import QRegularExpression
from PySide6.QtGui import QSyntaxHighlighter, QTextCharFormat, QFont, QColor

class SimpleCodeHighlighter(QSyntaxHighlighter):
    """简化版代码语法高亮器，只处理注释"""
    
    def __init__(self, parent=None):
        super().__init__(parent)
        
        # 初始化高亮规则列表
        self.highlighting_rules = []
        
        # 注释格式 - 绿色
        self.comment_format = QTextCharFormat()
        self.comment_format.setForeground(QColor(0, 128, 0))  # 绿色
        self.comment_format.setFontItalic(True)
        
        # 单行注释规则
        self.single_line_comment = QRegularExpression("//[^\n]*")
        
        # 多行注释规则
        self.multi_line_comment_start = QRegularExpression("/\\*")
        self.multi_line_comment_end = QRegularExpression("\\*/")
    
    def highlightBlock(self, text):
        """高亮文本块"""
        # 处理单行注释
        match_iterator = self.single_line_comment.globalMatch(text)
        while match_iterator.hasNext():
            match = match_iterator.next()
            self.setFormat(match.capturedStart(), match.capturedLength(), self.comment_format)
        
        # 处理多行注释
        self.setCurrentBlockState(0)
        
        start_index = 0
        if self.previousBlockState() != 1:
            start_match = self.multi_line_comment_start.match(text)
            start_index = start_match.capturedStart() if start_match.hasMatch() else -1
        
        while start_index >= 0:
            end_match = self.multi_line_comment_end.match(text, start_index)
            end_index = end_match.capturedStart() if end_match.hasMatch() else -1
            
            comment_length = 0
            if end_index == -1:
                self.setCurrentBlockState(1)
                comment_length = len(text) - start_index
            else:
                comment_length = end_index - start_index + end_match.capturedLength()
            
            self.setFormat(start_index, comment_length, self.comment_format)
            
            # 查找下一个多行注释开始
            next_match = self.multi_line_comment_start.match(text, start_index + comment_length)
            start_index = next_match.capturedStart() if next_match.hasMatch() else -1


class CppHighlighter(SimpleCodeHighlighter):
    """C++语法高亮器"""
    
    def __init__(self, parent=None):
        super().__init__(parent)
        
        # 关键字格式 - 蓝色
        keyword_format = QTextCharFormat()
        keyword_format.setForeground(QColor(0, 0, 255))
        keyword_format.setFontWeight(QFont.Bold)
        
        # C++关键字
        keywords = [
            "alignas", "alignof", "and", "and_eq", "asm", "atomic_cancel", "atomic_commit",
            "atomic_noexcept", "auto", "bitand", "bitor", "bool", "break", "case", "catch",
            "char", "char8_t", "char16_t", "char32_t", "class", "compl", "concept", "const",
            "consteval", "constexpr", "const_cast", "continue", "co_await", "co_return",
            "co_yield", "decltype", "default", "delete", "do", "double", "dynamic_cast",
            "else", "enum", "explicit", "export", "extern", "false", "float", "for",
            "friend", "goto", "if", "inline", "int", "long", "mutable", "namespace", "new",
            "noexcept", "not", "not_eq", "nullptr", "operator", "or", "or_eq", "private",
            "protected", "public", "reflexpr", "register", "reinterpret_cast", "requires",
            "return", "short", "signed", "sizeof", "static", "static_assert", "static_cast",
            "struct", "switch", "synchronized", "template", "this", "thread_local", "throw",
            "true", "try", "typedef", "typeid", "typename", "union", "unsigned", "using",
            "virtual", "void", "volatile", "wchar_t", "while", "xor", "xor_eq"
        ]
        
        # 添加关键字规则
        for keyword in keywords:
            pattern = QRegularExpression(f"\\b{keyword}\\b")
            self.highlighting_rules.append((pattern, keyword_format))
        
        # 预处理器指令格式 - 紫色
        preprocessor_format = QTextCharFormat()
        preprocessor_format.setForeground(QColor(128, 0, 128))
        
        self.highlighting_rules.append(
            (QRegularExpression("#[^\n]*"), preprocessor_format)
        )
        
        # 字符串格式 - 红色
        string_format = QTextCharFormat()
        string_format.setForeground(QColor(255, 0, 0))
        
        self.highlighting_rules.append(
            (QRegularExpression("\".*\""), string_format)
        )
        
        self.highlighting_rules.append(
            (QRegularExpression("'.*'"), string_format)
        )
        
        # 数字格式 - 深蓝色
        number_format = QTextCharFormat()
        number_format.setForeground(QColor(0, 100, 200))
        
        self.highlighting_rules.append(
            (QRegularExpression("\\b[0-9]+\\b"), number_format)
        )
    
    def highlightBlock(self, text):
        """高亮文本块 - 重写以处理所有规则"""
        # 首先应用父类的注释高亮
        super().highlightBlock(text)
        
        # 然后应用其他高亮规则
        for pattern, format in self.highlighting_rules:
            match_iterator = pattern.globalMatch(text)
            while match_iterator.hasNext():
                match = match_iterator.next()
                self.setFormat(match.capturedStart(), match.capturedLength(), format)


class CHighlighter(SimpleCodeHighlighter):
    """C语法高亮器"""
    
    def __init__(self, parent=None):
        super().__init__(parent)
        
        # C语言特有的关键字
        c_keywords = [
            "auto", "break", "case", "char", "const", "continue", "default", "do",
            "double", "else", "enum", "extern", "float", "for", "goto", "if",
            "int", "long", "register", "return", "short", "signed", "sizeof", "static",
            "struct", "switch", "typedef", "union", "unsigned", "void", "volatile", "while"
        ]
        
        # 关键字格式 - 蓝色
        keyword_format = QTextCharFormat()
        keyword_format.setForeground(QColor(0, 0, 255))
        keyword_format.setFontWeight(QFont.Bold)
        
        # 添加关键字规则
        for keyword in c_keywords:
            pattern = QRegularExpression(f"\\b{keyword}\\b")
            self.highlighting_rules.append((pattern, keyword_format))
        
        # 预处理器指令格式 - 紫色
        preprocessor_format = QTextCharFormat()
        preprocessor_format.setForeground(QColor(128, 0, 128))
        
        self.highlighting_rules.append(
            (QRegularExpression("#[^\n]*"), preprocessor_format)
        )
        
        # 字符串格式 - 红色
        string_format = QTextCharFormat()
        string_format.setForeground(QColor(255, 0, 0))
        
        self.highlighting_rules.append(
            (QRegularExpression("\".*\""), string_format)
        )
        
        self.highlighting_rules.append(
            (QRegularExpression("'.*'"), string_format)
        )
        
        # 数字格式 - 深蓝色
        number_format = QTextCharFormat()
        number_format.setForeground(QColor(0, 100, 200))
        
        self.highlighting_rules.append(
            (QRegularExpression("\\b[0-9]+\\b"), number_format)
        )
    
    def highlightBlock(self, text):
        """高亮文本块 - 重写以处理所有规则"""
        # 首先应用父类的注释高亮
        super().highlightBlock(text)
        
        # 然后应用其他高亮规则
        for pattern, format in self.highlighting_rules:
            match_iterator = pattern.globalMatch(text)
            while match_iterator.hasNext():
                match = match_iterator.next()
                self.setFormat(match.capturedStart(), match.capturedLength(), format)


def create_highlighter(file_path, parent=None):
    """根据文件类型创建相应的高亮器"""
    if not file_path:
        return None
    
    ext = os.path.splitext(file_path)[1].lower()
    
    if ext in {'.cpp', '.cc', '.cxx', '.hpp', '.hxx'}:
        return CppHighlighter(parent)
    elif ext in {'.c', '.h'}:
        return CHighlighter(parent)
    
    return None