import os
from PySide6.QtWidgets import (QTreeView, QFileSystemModel, QVBoxLayout, QHBoxLayout, 
                               QWidget, QPushButton, QLabel, QMenu, QMessageBox)
from PySide6.QtCore import Qt, QDir, QModelIndex
from PySide6.QtGui import QAction, QIcon, QFont

class FileBrowser(QWidget):
    def __init__(self, parent=None):
        super().__init__(parent)
        self.main_window = parent
        self.setup_ui()
        self.setup_connections()
    
    def setup_ui(self):
        """设置UI"""
        layout = QVBoxLayout(self)
        layout.setContentsMargins(5, 5, 5, 5)
        layout.setSpacing(5)
        
        # 标题栏
        title_layout = QHBoxLayout()
        self.title_label = QLabel("文件浏览器")
        self.title_label.setStyleSheet("""
            QLabel {
                font-weight: bold;
                color: #2c3e50;
                padding: 5px;
            }
        """)
        title_layout.addWidget(self.title_label)
        
        # 刷新按钮
        self.refresh_btn = QPushButton("刷新")
        self.refresh_btn.setStyleSheet("""
            QPushButton {
                background-color: #3498db;
                color: white;
                border: none;
                padding: 4px 8px;
                border-radius: 3px;
                font-size: 10px;
            }
            QPushButton:hover {
                background-color: #2980b9;
            }
        """)
        title_layout.addWidget(self.refresh_btn)
        
        title_layout.addStretch()
        layout.addLayout(title_layout)
        
        # 文件系统模型和视图
        self.model = QFileSystemModel()
        # 不设置根路径，保持为空
        
        # 设置过滤器，只显示目录和特定文件类型
        self.model.setFilter(QDir.AllDirs | QDir.Files | QDir.NoDotAndDotDot)
        self.model.setNameFilters(["*.c", "*.cpp", "*.cc", "*.cxx", "*.h", "*.hpp", "*.hxx", 
                                  "*.py", "*.java", "*.js", "*.html", "*.css", "*.txt"])
        self.model.setNameFilterDisables(False)
        
        self.tree_view = QTreeView()
        self.tree_view.setModel(self.model)
        # 初始时不设置根索引，保持为空
        self.tree_view.setAnimated(False)
        self.tree_view.setIndentation(20)
        self.tree_view.setSortingEnabled(True)
        
        # 隐藏不需要的列
        self.tree_view.hideColumn(1)  # 大小
        self.tree_view.hideColumn(2)  # 类型
        self.tree_view.hideColumn(3)  # 修改时间
        
        # 移除固定的样式表，让主题管理器控制样式
        # 只在初始时设置浅色主题样式
        self.apply_light_theme()
        
        layout.addWidget(self.tree_view)
    
    def apply_light_theme(self):
        """应用浅色主题样式"""
        self.tree_view.setStyleSheet("""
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
        """)
        
        self.title_label.setStyleSheet("""
            QLabel {
                font-weight: bold;
                color: #2c3e50;
                padding: 5px;
            }
        """)
    
    def apply_dark_theme(self):
        """应用深色主题样式"""
        self.tree_view.setStyleSheet("""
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
        """)
        
        self.title_label.setStyleSheet("""
            QLabel {
                font-weight: bold;
                color: #e0e0e0;
                padding: 5px;
            }
        """)
    
    def setup_connections(self):
        """设置信号连接"""
        self.tree_view.doubleClicked.connect(self.on_item_double_clicked)
        self.refresh_btn.clicked.connect(self.refresh)
        self.tree_view.setContextMenuPolicy(Qt.CustomContextMenu)
        self.tree_view.customContextMenuRequested.connect(self.show_context_menu)
    
    def on_item_double_clicked(self, index):
        """双击项目打开文件"""
        file_path = self.model.filePath(index)
        
        if os.path.isfile(file_path):
            self.main_window.open_file_from_path(file_path)
    
    def set_root_path(self, path):
        """设置根路径"""
        if os.path.exists(path):
            # 延迟初始化模型
            if not self.model.rootPath():
                self.model.setRootPath("")  # 先设置一个空路径
            
            self.tree_view.setRootIndex(self.model.index(path))
            # 设置根路径后，模型需要设置根路径才能显示内容
            self.model.setRootPath(path)
    
    def get_current_path(self):
        """获取当前路径"""
        return self.model.filePath(self.tree_view.currentIndex())
    
    def refresh(self):
        """刷新视图"""
        current_path = self.get_current_path()
        if current_path and os.path.exists(current_path):
            self.model.setRootPath(current_path)
    
    def show_context_menu(self, position):
        """显示右键菜单"""
        index = self.tree_view.indexAt(position)
        if not index.isValid():
            return
        
        file_path = self.model.filePath(index)
        menu = QMenu(self)
        
        if os.path.isfile(file_path):
            open_action = QAction("打开文件", self)
            open_action.triggered.connect(lambda: self.main_window.open_file_from_path(file_path))
            menu.addAction(open_action)
            
            open_in_new_tab_action = QAction("在新标签页打开", self)
            open_in_new_tab_action.triggered.connect(lambda: self.main_window.open_file_in_new_tab(file_path))
            menu.addAction(open_in_new_tab_action)
            
            menu.addSeparator()
            
            show_in_explorer_action = QAction("在文件管理器中显示", self)
            show_in_explorer_action.triggered.connect(lambda: self.show_in_explorer(file_path))
            menu.addAction(show_in_explorer_action)
        else:
            set_root_action = QAction("设置为根目录", self)
            set_root_action.triggered.connect(lambda: self.set_root_path(file_path))
            menu.addAction(set_root_action)
        
        menu.exec_(self.tree_view.mapToGlobal(position))
    
    def show_in_explorer(self, file_path):
        """在文件管理器中显示文件"""
        try:
            if os.name == 'nt':  # Windows
                os.startfile(os.path.dirname(file_path))
            elif os.name == 'posix':  # Linux, macOS
                import subprocess
                subprocess.run(['xdg-open', os.path.dirname(file_path)])
        except Exception as e:
            QMessageBox.warning(self, "错误", f"无法打开文件管理器: {str(e)}")
    
    def set_font(self, font):
        """设置字体"""
        self.title_label.setFont(font)
        self.refresh_btn.setFont(font)
        self.tree_view.setFont(font)
    
    def set_theme(self, theme):
        """设置主题"""
        if theme == "light":
            self.apply_light_theme()
        else:
            self.apply_dark_theme()