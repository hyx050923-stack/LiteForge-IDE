from PySide6.QtCore import Qt

class ThemeManager:
    """主题管理类"""
    
    def __init__(self):
        self.current_theme = "light"
        self.themes = {
            "light": self.get_light_theme(),
            "dark": self.get_dark_theme()
        }
    
    def get_light_theme(self):
        """获取浅色主题样式"""
        return """
            QMainWindow {
                background-color: #f5f5f5;
            }
            QMenuBar {
                background-color: #e0e0e0;
                border-bottom: 1px solid #cccccc;
                padding: 4px;
            }
            QMenuBar::item {
                background-color: transparent;
                padding: 6px 12px;
                border-radius: 4px;
            }
            QMenuBar::item:selected {
                background-color: #d0d0d0;
            }
            QMenu {
                background-color: #ffffff;
                border: 1px solid #cccccc;
                border-radius: 4px;
                padding: 4px;
            }
            QMenu::item {
                padding: 6px 24px 6px 20px;
                border-radius: 3px;
            }
            QMenu::item:selected {
                background-color: #3498db;
                color: white;
            }
            QToolBar {
                background-color: #e8e8e8;
                border: none;
                border-bottom: 1px solid #cccccc;
                spacing: 5px;
                padding: 5px;
            }
            QStatusBar {
                background-color: #e0e0e0;
                border-top: 1px solid #cccccc;
                color: #555555;
            }
            QTextEdit {
                background-color: #ffffff;
                color: #000000;
                border: 1px solid #cccccc;
                border-radius: 4px;
                padding: 8px;
                selection-background-color: #3498db;
                font-family: 'Courier New', monospace;
            }
            /* 文件浏览器样式 - 浅色主题 */
            QTreeView {
                background-color: #f8f9fa;
                border: 1px solid #bdc3c7;
                border-radius: 3px;
                color: #2c3e50;
            }
            QTreeView::item {
                padding: 5px;
            }
            QTreeView::item:selected {
                background-color: #3498db;
                color: white;
            }
            QTreeView::item:hover {
                background-color: #ecf0f1;
            }
        """

    def get_dark_theme(self):
        """获取深色主题样式"""
        return """
            QMainWindow {
                background-color: #2b2b2b;
                color: #e0e0e0;
            }
            QMenuBar {
                background-color: #3c3c3c;
                color: #e0e0e0;
                border-bottom: 1px solid #555555;
                padding: 4px;
            }
            QMenuBar::item {
                background-color: transparent;
                padding: 6px 12px;
                border-radius: 4px;
            }
            QMenuBar::item:selected {
                background-color: #555555;
            }
            QMenu {
                background-color: #3c3c3c;
                color: #e0e0e0;
                border: 1px solid #555555;
                border-radius: 4px;
                padding: 4px;
            }
            QMenu::item {
                padding: 6px 24px 6px 20px;
                border-radius: 3px;
            }
            QMenu::item:selected {
                background-color: #3498db;
                color: white;
            }
            QToolBar {
                background-color: #3c3c3c;
                color: #e0e0e0;
                border: none;
                border-bottom: 1px solid #555555;
                spacing: 5px;
                padding: 5px;
            }
            QStatusBar {
                background-color: #3c3c3c;
                color: #e0e0e0;
                border-top: 1px solid #555555;
            }
            QTextEdit {
                background-color: #1e1e1e;
                color: #e0e0e0;
                border: 1px solid #555555;
                border-radius: 4px;
                padding: 8px;
                selection-background-color: #3498db;
                font-family: 'Courier New', monospace;
            }
            /* 文件浏览器样式 - 深色主题 */
            QTreeView {
                background-color: #1e1e1e;
                border: 1px solid #555555;
                border-radius: 3px;
                color: #e0e0e0;
            }
            QTreeView::item {
                padding: 5px;
                color: #e0e0e0;
            }
            QTreeView::item:selected {
                background-color: #3498db;
                color: white;
            }
            QTreeView::item:hover {
                background-color: #3c3c3c;
            }
        """
    
    def apply_theme(self, widget, theme):
        """应用主题"""
        self.current_theme = theme
        
        # 应用基础主题样式
        widget.setStyleSheet(self.themes[theme])
        
        # 如果是主窗口，还需要更新文本区域的高亮颜色
        if hasattr(widget, 'text_area') and hasattr(widget, 'highlighter'):
            # 重新应用高亮器以更新颜色
            if widget.highlighter and widget.file_handler.current_file:
                widget.setup_highlighter(widget.file_handler.current_file)
    
    def get_text_edit_style(self, theme):
        """获取文本编辑器的样式"""
        if theme == "light":
            return """
                QTextEdit {
                    background-color: #ffffff;
                    color: #000000;
                    border: 1px solid #cccccc;
                    border-radius: 4px;
                    padding: 8px;
                    selection-background-color: #3498db;
                    font-family: 'Courier New', monospace;
                }
            """
        else:
            return """
                QTextEdit {
                    background-color: #1e1e1e;
                    color: #e0e0e0;
                    border: 1px solid #555555;
                    border-radius: 4px;
                    padding: 8px;
                    selection-background-color: #3498db;
                    font-family: 'Courier New', monospace;
                }
            """