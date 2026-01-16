import os
from PySide6.QtGui import QSyntaxHighlighter, QTextCharFormat, QFont, QColor
from PySide6.QtCore import QRegularExpression

class SimpleCodeHighlighter(QSyntaxHighlighter):
    """简化版代码语法高亮器，只处理注释"""
    
    def __init__(self, parent=None):
        super().__init__(parent)
        
        self.highlighting_rules = []
        
        # 注释格式 - 绿色 (更柔和的绿色)
        self.comment_format = QTextCharFormat()
        self.comment_format.setForeground(QColor(106, 153, 85))
        self.comment_format.setFontItalic(True)
        
        # 单行注释规则
        self.single_line_comment = QRegularExpression("//[^\n]*")
        
        # 多行注释规则
        self.multi_line_comment_start = QRegularExpression("/\\*")
        self.multi_line_comment_end = QRegularExpression("\\*/")
    
    def highlightBlock(self, text):
        """高亮文本块"""
        # 1. 先应用子类定义的规则 (关键字、函数、类名等)
        for pattern, format in self.highlighting_rules:
            match_iterator = pattern.globalMatch(text)
            while match_iterator.hasNext():
                match = match_iterator.next()
                self.setFormat(match.capturedStart(), match.capturedLength(), format)

        # 2. 处理单行注释 (注释优先级高，覆盖前面的规则)
        match_iterator = self.single_line_comment.globalMatch(text)
        while match_iterator.hasNext():
            match = match_iterator.next()
            self.setFormat(match.capturedStart(), match.capturedLength(), self.comment_format)
        
        # 3. 处理多行注释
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
            
            next_match = self.multi_line_comment_start.match(text, start_index + comment_length)
            start_index = next_match.capturedStart() if next_match.hasMatch() else -1


class CppHighlighter(SimpleCodeHighlighter):
    """C++语法高亮器 (优化版：去除了变量高亮)"""
    
    def __init__(self, parent=None):
        super().__init__(parent)
        
        # 1. 函数名 (黄色/淡黄)
        # 匹配规则：单词后面紧跟左括号
        function_format = QTextCharFormat()
        function_format.setForeground(QColor(220, 220, 170) if self._is_dark() else QColor(121, 94, 38))
        self.highlighting_rules.append((QRegularExpression("\\b[a-zA-Z_]\\w*(?=\\()"), function_format))

        # 2. 类型/类名 (青色/蓝绿色) 
        # 简单启发式：首字母大写 (如 MyClass, Vector)
        class_format = QTextCharFormat()
        class_format.setForeground(QColor(78, 201, 176) if self._is_dark() else QColor(43, 145, 175))
        self.highlighting_rules.append((QRegularExpression("\\b[A-Z]\\w*\\b"), class_format))

        # 3. 关键字 (蓝色/粉色) 
        # 必须放在函数/类名之后添加，确保覆盖 (例如 if( 不会被识别为函数)
        keyword_format = QTextCharFormat()
        keyword_format.setForeground(QColor(86, 156, 214) if self._is_dark() else QColor(0, 0, 255))
        keyword_format.setFontWeight(QFont.Bold)
        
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
            "virtual", "void", "volatile", "wchar_t", "while", "xor", "xor_eq",
            "std", "vector", "string", "map", "cout", "cin", "endl"
        ]
        
        for keyword in keywords:
            pattern = QRegularExpression(f"\\b{keyword}\\b")
            self.highlighting_rules.append((pattern, keyword_format))
        
        # 4. 数字 (浅绿/深绿)
        number_format = QTextCharFormat()
        number_format.setForeground(QColor(181, 206, 168) if self._is_dark() else QColor(9, 134, 88))
        self.highlighting_rules.append((QRegularExpression("\\b\\d+\\b"), number_format))
        self.highlighting_rules.append((QRegularExpression("\\b0x[0-9a-fA-F]+\\b"), number_format))

        # 5. 预处理器指令 (紫色)
        preprocessor_format = QTextCharFormat()
        preprocessor_format.setForeground(QColor(197, 134, 192) if self._is_dark() else QColor(128, 0, 128))
        self.highlighting_rules.append((QRegularExpression("#[^\\n]*"), preprocessor_format))
        
        # 6. 字符串 (橙色/砖红)
        string_format = QTextCharFormat()
        string_format.setForeground(QColor(206, 145, 120) if self._is_dark() else QColor(163, 21, 21))
        self.highlighting_rules.append((QRegularExpression("\".*\""), string_format))
        self.highlighting_rules.append((QRegularExpression("'.*'"), string_format))

    def _is_dark(self):
        return True # 默认使用深色优化配色，更加通用


class CHighlighter(SimpleCodeHighlighter):
    """C语法高亮器"""
    
    def __init__(self, parent=None):
        super().__init__(parent)
        
        # 1. 函数
        function_format = QTextCharFormat()
        function_format.setForeground(QColor(220, 220, 170) if True else QColor(121, 94, 38))
        self.highlighting_rules.append((QRegularExpression("\\b[a-zA-Z_]\\w*(?=\\()"), function_format))

        # 2. 关键字
        c_keywords = [
            "auto", "break", "case", "char", "const", "continue", "default", "do",
            "double", "else", "enum", "extern", "float", "for", "goto", "if",
            "int", "long", "register", "return", "short", "signed", "sizeof", "static",
            "struct", "switch", "typedef", "union", "unsigned", "void", "volatile", "while",
            "printf", "scanf", "NULL"
        ]
        
        keyword_format = QTextCharFormat()
        keyword_format.setForeground(QColor(86, 156, 214) if True else QColor(0, 0, 255))
        keyword_format.setFontWeight(QFont.Bold)
        
        for keyword in c_keywords:
            pattern = QRegularExpression(f"\\b{keyword}\\b")
            self.highlighting_rules.append((pattern, keyword_format))
            
        # 3. 数字
        number_format = QTextCharFormat()
        number_format.setForeground(QColor(181, 206, 168) if True else QColor(9, 134, 88))
        self.highlighting_rules.append((QRegularExpression("\\b\\d+\\b"), number_format))
        
        # 4. 预处理
        preprocessor_format = QTextCharFormat()
        preprocessor_format.setForeground(QColor(197, 134, 192) if True else QColor(128, 0, 128))
        self.highlighting_rules.append((QRegularExpression("#[^\\n]*"), preprocessor_format))
        
        # 5. 字符串
        string_format = QTextCharFormat()
        string_format.setForeground(QColor(206, 145, 120) if True else QColor(163, 21, 21))
        self.highlighting_rules.append((QRegularExpression("\".*\""), string_format))
        self.highlighting_rules.append((QRegularExpression("'.*'"), string_format))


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