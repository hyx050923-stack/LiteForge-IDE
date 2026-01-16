import os
from PySide6.QtWidgets import QMessageBox, QFileDialog

class FileHandler:
    """文件处理类"""
    
    SUPPORTED_EXTENSIONS = {
        'c', 'cpp', 'cc', 'cxx', 'h', 'hpp', 
        'txt', 'py', 'java', 'js', 'html', 'css'
    }
    
    TEXT_ENCODINGS = ["utf-8", "gbk", "gb2312", "big5", "shift-jis", "iso-8859-1"]
    
    def __init__(self, text_area, statusbar):
        self.text_area = text_area
        self.statusbar = statusbar
        self.current_file = None
        self.file_encoding = "utf-8"
    
    def is_code_file(self, file_path):
        """检查是否为代码文件"""
        if not file_path:
            return False
        ext = os.path.splitext(file_path)[1].lower().lstrip('.')
        return ext in self.SUPPORTED_EXTENSIONS
    
    def get_file_type(self, file_path):
        """获取文件类型"""
        if not file_path:
            return "text"
        ext = os.path.splitext(file_path)[1].lower().lstrip('.')
        if ext in {'c', 'cpp', 'cc', 'cxx', 'h', 'hpp'}:
            return "c_cpp"
        return "text"
    
    def new_file(self):
        """创建新文件"""
        self.text_area.clear()
        self.current_file = None
        return "未命名"
    
    def open_file(self, parent):
        """打开文件"""
        file_path, _ = QFileDialog.getOpenFileName(
            parent, 
            "打开文件", 
            "", 
            "代码文件 (*.c *.cpp *.h *.hpp *.py *.java *.js *.html *.css);;文本文件 (*.txt);;所有文件 (*)"
        )
        return file_path
    
    def save_file(self, parent):
        """保存文件"""
        if self.current_file:
            try:
                content = self.text_area.toPlainText()
                with open(self.current_file, 'w', encoding=self.file_encoding) as file:
                    file.write(content)
                return True, f"已保存: {os.path.basename(self.current_file)}"
            except Exception as e:
                return False, f"无法保存文件: {str(e)}"
        else:
            return self.save_as_file(parent)
    
    def save_as_file(self, parent):
        """另存为"""
        file_path, _ = QFileDialog.getSaveFileName(
            parent, 
            "另存为", 
            "", 
            "代码文件 (*.c *.cpp *.h *.hpp *.py *.java *.js *.html *.css);;文本文件 (*.txt);;所有文件 (*)"
        )
        if file_path:
            return self.save_as_file_with_path(parent, file_path)
        return False, ""
    
    def save_as_file_with_path(self, parent, file_path):
        """使用指定路径另存为"""
        try:
            content = self.text_area.toPlainText()
            with open(file_path, 'w', encoding=self.file_encoding) as file:
                file.write(content)
            self.current_file = file_path
            return True, f"已保存: {os.path.basename(file_path)}"
        except Exception as e:
            return False, f"无法保存文件: {str(e)}"
    
    def open_file_with_encoding(self, file_path):
        """根据指定编码打开文件"""
        try:
            with open(file_path, 'r', encoding=self.file_encoding) as file:
                content = file.read()
            self.text_area.setPlainText(content)
            self.current_file = file_path
            return True, f"已打开: {os.path.basename(file_path)}"
        except UnicodeDecodeError:
            # 尝试使用其他常见编码
            for encoding in self.TEXT_ENCODINGS:
                if encoding == self.file_encoding:
                    continue
                try:
                    with open(file_path, 'r', encoding=encoding) as file:
                        content = file.read()
                    self.text_area.setPlainText(content)
                    self.current_file = file_path
                    self.file_encoding = encoding
                    return True, f"已打开: {os.path.basename(file_path)} (编码: {encoding})"
                except UnicodeDecodeError:
                    continue
            
            return False, "无法解码文件，请尝试其他编码格式。"
        except Exception as e:
            return False, f"无法打开文件: {str(e)}"