import os
import sys
import subprocess
from PySide6.QtWidgets import (QApplication, QMainWindow, QMenuBar, QMenu, QVBoxLayout, 
                               QWidget, QTextEdit, QStatusBar, QToolBar, QPushButton, 
                               QLabel, QDialog, QDialogButtonBox, QFileDialog, QMessageBox,
                               QHBoxLayout, QScrollArea, QSizePolicy, QSpacerItem, QFrame, 
                               QComboBox, QSplitter, QTabWidget)
from PySide6.QtGui import QAction, QFont, QIcon, QTextCursor, QPalette, QColor, QKeySequence, QPainter
from PySide6.QtCore import Qt, QSize, QProcess, QTextStream, QIODevice

# 修复导入路径
try:
    from ui.about_dialog import AboutDialog
    from ui.components import create_tool_button, create_status_bar, create_tool_bar, create_text_area
    from ui.file_browser import FileBrowser
    from ui.find_replace_dialog import FindReplaceDialog  # 新增导入
    from core.file_handler import FileHandler
    from core.theme_manager import ThemeManager
    from compiler.code_compiler import CodeCompiler
    from utils.helpers import center_window, get_scaled_font, update_text_stats, is_c_cpp_file
    from core.highlighter import create_highlighter
except ImportError:
    # 如果直接运行 main_window.py，使用相对导入
    import sys
    import os
    sys.path.append(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
    
    from ui.about_dialog import AboutDialog
    from ui.components import create_tool_button, create_status_bar, create_tool_bar, create_text_area
    from ui.file_browser import FileBrowser
    from ui.find_replace_dialog import FindReplaceDialog  # 新增导入
    from core.file_handler import FileHandler
    from core.theme_manager import ThemeManager
    from compiler.code_compiler import CodeCompiler
    from utils.helpers import center_window, get_scaled_font, update_text_stats, is_c_cpp_file
    from core.highlighter import create_highlighter



class TextReader(QMainWindow):
    def __init__(self, file_path=None):
        super().__init__()
        
        # 初始化缩放因子
        self.scale_factor = float(os.environ.get("TEXT_READER_SCALE", "1.5"))
        
        # 初始化管理器
        self.theme_manager = ThemeManager()
        self.file_handler = FileHandler(None, None)  # 稍后设置
        self.compiler = CodeCompiler()
        
        # 语法高亮器
        self.highlighter = None
        
        # 查找替换对话框
        self.find_replace_dialog = None
        
        # 进程用于运行编译后的程序
        self.process = QProcess(self)
        self.process.readyReadStandardOutput.connect(self.read_output)
        self.process.readyReadStandardError.connect(self.read_error)
        self.process.finished.connect(self.process_finished)
        
        # 设置窗口
        self.setup_window()
        
        # 创建UI组件
        self.create_ui_components()
        
        # 初始化文件处理器
        self.file_handler = FileHandler(self.text_area, self.statusbar)
        
        # 应用主题
        self.theme_manager.apply_theme(self, self.theme_manager.current_theme)
        
        # 窗口居中显示
        center_window(self)
        
        # 更新状态栏
        self.update_statusbar()
        
        # 若传入文件路径，自动打开
        if file_path:
            success, message = self.file_handler.open_file_with_encoding(file_path)
            if success:
                self.statusbar.showMessage(message)
                self.setWindowTitle(f"代码阅读器 - {os.path.basename(file_path)}")
                # 设置语法高亮
                self.setup_highlighter(file_path)
                # 设置文件浏览器路径
                self.file_browser.set_root_path(os.path.dirname(file_path))
            else:
                QMessageBox.critical(self, "错误", message)
    
    def setup_window(self):
        """设置窗口属性"""
        base_width, base_height = 1200, 700  # 增加宽度以容纳文件浏览器
        self.window_width = int(base_width * self.scale_factor)
        self.window_height = int(base_height * self.scale_factor)
        self.setMinimumSize(800, 400)  # 增加最小宽度
        self.resize(self.window_width, self.window_height)
        self.setWindowTitle("LiteForge IDE")
        
        # 设置字体
        self.text_font_size = int(16 * self.scale_factor)
        self.menu_bar_font_size = int(10 * self.scale_factor)
        self.tool_bar_font_size = int(10 * self.scale_factor)
        self.status_bar_font_size = int(9 * self.scale_factor)
        self.output_font_size = int(12 * self.scale_factor)  # 输出区域字体大小
        self.file_browser_font_size = int(10 * self.scale_factor)  # 文件浏览器字体大小
        
        self.current_font = get_scaled_font(16, self.scale_factor)
        self.menu_bar_font = get_scaled_font(10, self.scale_factor)
        self.tool_bar_font = get_scaled_font(10, self.scale_factor)
        self.status_bar_font = get_scaled_font(9, self.scale_factor)
        self.output_font = get_scaled_font(12, self.scale_factor)  # 输出区域字体
        self.file_browser_font = get_scaled_font(10, self.scale_factor)  # 文件浏览器字体
    
    def setup_highlighter(self, file_path):
        """设置语法高亮器"""
        # 移除旧的高亮器
        if self.highlighter:
            self.highlighter.setDocument(None)
            self.highlighter.deleteLater()
            self.highlighter = None
        
        # 创建新的高亮器
        self.highlighter = create_highlighter(file_path, self.text_area.document())
        
        # 更新状态栏显示高亮状态
        if self.highlighter:
            ext = os.path.splitext(file_path)[1].lower()
            self.statusbar.showMessage(f"已启用 {ext.upper()} 语法高亮", 3000)

    def create_ui_components(self):
        """创建UI组件"""
        self.create_main_splitter()
        self.create_menu()
        self.create_toolbar()
        self.create_statusbar()

    def create_main_splitter(self):
        """创建主分割器（包含文件浏览器和编辑区域）"""
        # 创建中央部件
        central_widget = QWidget()
        self.setCentralWidget(central_widget)
        main_layout = QHBoxLayout(central_widget)
        main_layout.setContentsMargins(5, 5, 5, 5)
        main_layout.setSpacing(5)
        
        # 创建水平分割器
        self.main_splitter = QSplitter(Qt.Horizontal)
        main_layout.addWidget(self.main_splitter)
        
        # 创建文件浏览器
        self.file_browser = FileBrowser(self)
        self.file_browser.set_font(self.file_browser_font)  # 设置文件浏览器字体
        self.main_splitter.addWidget(self.file_browser)
        
        # 创建右侧编辑区域分割器（垂直）
        self.editor_splitter = QSplitter(Qt.Vertical)
        self.main_splitter.addWidget(self.editor_splitter)
        
        # 创建文本区域
        self.create_text_area()
        
        # 创建输出区域
        self.create_output_area()
        
        # 设置分割比例 (20% 文件浏览器, 80% 编辑区域)
        self.main_splitter.setSizes([
            int(self.window_width * 0.2), 
            int(self.window_width * 0.8)
        ])
        
        # 设置编辑区域分割比例 (70% 文本区域, 30% 输出区域)
        self.editor_splitter.setSizes([
            int(self.window_height * 0.7), 
            int(self.window_height * 0.3)
        ])
    
    def create_text_area(self):
        """创建文本区域"""
        self.text_area = create_text_area(self, self.current_font, self.theme_manager.current_theme)
        self.editor_splitter.addWidget(self.text_area)
    
    def create_output_area(self):
        """创建输出区域"""
        # 创建输出区域容器
        output_container = QWidget()
        output_layout = QVBoxLayout(output_container)
        output_layout.setContentsMargins(0, 0, 0, 0)
        output_layout.setSpacing(5)
        
        # 输出区域标题
        self.output_title = QLabel("输出结果")
        self.output_title.setFont(self.tool_bar_font)
        self.output_title.setStyleSheet("""
            QLabel {
                font-weight: bold;
                color: #2c3e50;
                padding: 5px;
                background-color: #ecf0f1;
                border-radius: 3px;
            }
        """)
        output_layout.addWidget(self.output_title)
        
        # 创建输出文本区域
        self.output_area = QTextEdit()
        self.output_area.setReadOnly(True)
        self.output_area.setFont(self.output_font)
        self.output_area.setStyleSheet("""
            QTextEdit {
                background-color: #f8f9fa;
                color: #2c3e50;
                border: 1px solid #bdc3c7;
                border-radius: 3px;
                padding: 8px;
            }
        """)
        output_layout.addWidget(self.output_area)
        
        # 输出区域按钮
        button_layout = QHBoxLayout()
        
        self.run_btn = create_tool_button("运行", self.tool_bar_font)
        self.run_btn.clicked.connect(self.run_program)
        self.run_btn.setEnabled(False)
        button_layout.addWidget(self.run_btn)
        
        self.stop_btn = create_tool_button("停止", self.tool_bar_font)
        self.stop_btn.clicked.connect(self.stop_program)
        self.stop_btn.setEnabled(False)
        button_layout.addWidget(self.stop_btn)
        
        self.clear_output_btn = create_tool_button("清空输出", self.tool_bar_font)
        self.clear_output_btn.clicked.connect(self.clear_output)
        button_layout.addWidget(self.clear_output_btn)
        
        button_layout.addStretch()
        output_layout.addLayout(button_layout)
        
        # 将输出区域添加到分割器
        self.editor_splitter.addWidget(output_container)
    
    def create_menu(self):
        """创建菜单栏"""
        menubar = self.menuBar()
        menubar.setFont(self.menu_bar_font)
        
        # 文件菜单
        self.create_file_menu(menubar)
        
        # 编辑菜单
        self.create_edit_menu(menubar)
        
        # 查看菜单
        self.create_view_menu(menubar)
        
        # 编码菜单
        self.create_encoding_menu(menubar)
        
        # 编译菜单
        self.create_compile_menu(menubar)
        
        # 运行菜单
        self.create_run_menu(menubar)
        
        # 帮助菜单
        self.create_help_menu(menubar)
    
    def create_file_menu(self, menubar):
        """创建文件菜单"""
        file_menu = menubar.addMenu("文件")
        file_menu.setFont(self.menu_bar_font)
        
        new_action = QAction("新建", self)
        new_action.setShortcut(QKeySequence.New)
        new_action.setFont(self.menu_bar_font)
        new_action.triggered.connect(self.new_file)
        file_menu.addAction(new_action)
        
        open_action = QAction("打开", self)
        open_action.setShortcut(QKeySequence.Open)
        open_action.setFont(self.menu_bar_font)
        open_action.triggered.connect(self.open_file)
        file_menu.addAction(open_action)

        # 新增：打开文件夹
        open_folder_action = QAction("打开文件夹", self)
        open_folder_action.setShortcut("Ctrl+Shift+O")
        open_folder_action.setFont(self.menu_bar_font)
        open_folder_action.triggered.connect(self.open_folder)
        file_menu.addAction(open_folder_action)

        save_action = QAction("保存", self)
        save_action.setShortcut(QKeySequence.Save)
        save_action.setFont(self.menu_bar_font)
        save_action.triggered.connect(self.save_file)
        file_menu.addAction(save_action)

        save_as_action = QAction("另存为", self)
        save_as_action.setShortcut(QKeySequence.SaveAs)
        save_as_action.setFont(self.menu_bar_font)
        save_as_action.triggered.connect(self.save_as_file)
        file_menu.addAction(save_as_action)

        file_menu.addSeparator()

        exit_action = QAction("退出", self)
        exit_action.setShortcut(QKeySequence.Quit)
        exit_action.setFont(self.menu_bar_font)
        exit_action.triggered.connect(self.close)
        file_menu.addAction(exit_action)
    
    def create_view_menu(self, menubar):
        """创建查看菜单"""
        view_menu = menubar.addMenu("查看")
        view_menu.setFont(self.menu_bar_font)
        
        # 文件浏览器显示/隐藏
        toggle_file_browser_action = QAction("显示/隐藏文件浏览器", self)
        toggle_file_browser_action.setShortcut("Ctrl+Shift+F")
        toggle_file_browser_action.setFont(self.menu_bar_font)
        toggle_file_browser_action.triggered.connect(self.toggle_file_browser)
        view_menu.addAction(toggle_file_browser_action)
        
        view_menu.addSeparator()
        
        # 字体大小选项
        font_size_menu = QMenu("字体大小", self)
        font_size_menu.setFont(self.menu_bar_font)
        for size in [10, 12, 14, 16, 18, 20, 24, 28, 32]:
            font_size_action = QAction(f"{size}号", self)
            font_size_action.setFont(self.menu_bar_font)
            font_size_action.triggered.connect(lambda checked, s=size: self.set_font_size(s))
            font_size_menu.addAction(font_size_action)
        view_menu.addMenu(font_size_menu)

        # 缩放选项
        scale_menu = QMenu("缩放比例", self)
        scale_menu.setFont(self.menu_bar_font)
        for factor in [0.75, 1.0, 1.25, 1.5, 1.75, 2.0]:
            scale_action = QAction(f"{factor}倍", self)
            scale_action.setFont(self.menu_bar_font)
            scale_action.triggered.connect(lambda checked, f=factor: self.set_scale_factor(f))
            scale_menu.addAction(scale_action)
        view_menu.addMenu(scale_menu)
        
        view_menu.addSeparator()
        
        # 主题选项
        theme_menu = QMenu("主题", self)
        theme_menu.setFont(self.menu_bar_font)
        
        light_theme_action = QAction("浅色主题", self)
        light_theme_action.setFont(self.menu_bar_font)
        light_theme_action.triggered.connect(lambda: self.set_theme("light"))
        theme_menu.addAction(light_theme_action)
        
        dark_theme_action = QAction("深色主题", self)
        dark_theme_action.setFont(self.menu_bar_font)
        dark_theme_action.triggered.connect(lambda: self.set_theme("dark"))
        theme_menu.addAction(dark_theme_action)
        
        view_menu.addMenu(theme_menu)
    
    def create_toolbar(self):
        """创建工具栏"""
        toolbar = create_tool_bar(self, self.tool_bar_font)
        self.addToolBar(toolbar)
        
        # 文件操作按钮
        new_btn = create_tool_button("新建", self.tool_bar_font)
        new_btn.clicked.connect(self.new_file)
        toolbar.addWidget(new_btn)
        
        open_btn = create_tool_button("打开", self.tool_bar_font)
        open_btn.clicked.connect(self.open_file)
        toolbar.addWidget(open_btn)
        
        # 新增：打开文件夹按钮
        open_folder_btn = create_tool_button("打开文件夹", self.tool_bar_font)
        open_folder_btn.clicked.connect(self.open_folder)
        toolbar.addWidget(open_folder_btn)
        
        save_btn = create_tool_button("保存", self.tool_bar_font)
        save_btn.clicked.connect(self.save_file)
        toolbar.addWidget(save_btn)
        
        toolbar.addSeparator()
        
        # 新增：查找按钮
        find_btn = create_tool_button("查找", self.tool_bar_font)
        find_btn.clicked.connect(self.show_find_replace_dialog)
        toolbar.addWidget(find_btn)
        
        toolbar.addSeparator()
        
        # 编译按钮
        self.compile_btn = create_tool_button("编译", self.tool_bar_font)
        self.compile_btn.clicked.connect(self.compile_current_file)
        self.compile_btn.setEnabled(False)
        toolbar.addWidget(self.compile_btn)
        
        # 运行按钮
        self.run_btn_toolbar = create_tool_button("运行", self.tool_bar_font)
        self.run_btn_toolbar.clicked.connect(self.run_program)
        self.run_btn_toolbar.setEnabled(False)
        toolbar.addWidget(self.run_btn_toolbar)
        
        # 停止按钮
        self.stop_btn_toolbar = create_tool_button("停止", self.tool_bar_font)
        self.stop_btn_toolbar.clicked.connect(self.stop_program)
        self.stop_btn_toolbar.setEnabled(False)
        toolbar.addWidget(self.stop_btn_toolbar)
        
        # 连接信号，在文件变化时更新编译按钮状态
        self.text_area.textChanged.connect(self.update_compile_button)
        
        toolbar.addSeparator()
        
        # 字体大小选择
        font_size_label = QLabel("字体:")
        font_size_label.setFont(self.tool_bar_font)
        toolbar.addWidget(font_size_label)
        
        self.font_size_combo = QComboBox()
        self.font_size_combo.setFont(self.tool_bar_font)
        self.font_size_combo.addItems(["10", "12", "14", "16", "18", "20", "24", "28", "32"])
        self.font_size_combo.setCurrentText(str(self.text_font_size))
        self.font_size_combo.currentTextChanged.connect(lambda s: self.set_font_size(int(s)))
        self.font_size_combo.setStyleSheet("""
            QComboBox {
                padding: 5px;
                border: 1px solid #cccccc;
                border-radius: 4px;
                min-width: 60px;
            }
        """)
        toolbar.addWidget(self.font_size_combo)
        
        # 添加可伸缩空间
        spacer = QWidget()
        spacer.setSizePolicy(QSizePolicy.Expanding, QSizePolicy.Preferred)
        toolbar.addWidget(spacer)
        
        # 显示信息
        self.info_label = QLabel(f"缩放: {self.scale_factor}倍 | 主题: {self.theme_manager.current_theme}")
        self.info_label.setFont(self.tool_bar_font)
        toolbar.addWidget(self.info_label)

    def create_edit_menu(self, menubar):
        """创建编辑菜单"""
        edit_menu = menubar.addMenu("编辑")
        edit_menu.setFont(self.menu_bar_font)
        
        undo_action = QAction("撤销", self)
        undo_action.setShortcut(QKeySequence.Undo)
        undo_action.setFont(self.menu_bar_font)
        undo_action.triggered.connect(self.text_area.undo)
        edit_menu.addAction(undo_action)
        
        redo_action = QAction("重做", self)
        redo_action.setShortcut(QKeySequence.Redo)
        redo_action.setFont(self.menu_bar_font)
        redo_action.triggered.connect(self.text_area.redo)
        edit_menu.addAction(redo_action)
        
        edit_menu.addSeparator()
        
        cut_action = QAction("剪切", self)
        cut_action.setShortcut(QKeySequence.Cut)
        cut_action.setFont(self.menu_bar_font)
        cut_action.triggered.connect(self.text_area.cut)
        edit_menu.addAction(cut_action)
        
        copy_action = QAction("复制", self)
        copy_action.setShortcut(QKeySequence.Copy)
        copy_action.setFont(self.menu_bar_font)
        copy_action.triggered.connect(self.text_area.copy)
        edit_menu.addAction(copy_action)
        
        paste_action = QAction("粘贴", self)
        paste_action.setShortcut(QKeySequence.Paste)
        paste_action.setFont(self.menu_bar_font)
        paste_action.triggered.connect(self.text_area.paste)
        edit_menu.addAction(paste_action)
        
        select_all_action = QAction("全选", self)
        select_all_action.setShortcut(QKeySequence.SelectAll)
        select_all_action.setFont(self.menu_bar_font)
        select_all_action.triggered.connect(self.text_area.selectAll)
        edit_menu.addAction(select_all_action)
        
        edit_menu.addSeparator()
        
        # 新增：查找和替换
        find_action = QAction("查找和替换", self)
        find_action.setShortcut(QKeySequence.Find)
        find_action.setFont(self.menu_bar_font)
        find_action.triggered.connect(self.show_find_replace_dialog)
        edit_menu.addAction(find_action)
    
    
    def create_encoding_menu(self, menubar):
        """创建编码菜单"""
        encoding_menu = menubar.addMenu("编码")
        encoding_menu.setFont(self.menu_bar_font)
        
        encodings = ["utf-8", "gbk", "gb2312", "big5", "shift-jis", "iso-8859-1"]
        for encoding in encodings:
            encoding_action = QAction(encoding, self)
            encoding_action.setFont(self.menu_bar_font)
            encoding_action.triggered.connect(lambda checked, e=encoding: self.set_encoding(e))
            encoding_menu.addAction(encoding_action)
    
    def create_compile_menu(self, menubar):
        """创建编译菜单"""
        compile_menu = menubar.addMenu("编译")
        compile_menu.setFont(self.menu_bar_font)
        
        compile_action = QAction("编译当前文件", self)
        compile_action.setShortcut("Ctrl+B")
        compile_action.setFont(self.menu_bar_font)
        compile_action.triggered.connect(self.compile_current_file)
        compile_menu.addAction(compile_action)
        
        # 仅在C/C++文件时启用编译
        compile_action.setEnabled(False)
        self.text_area.textChanged.connect(
            lambda: compile_action.setEnabled(
                is_c_cpp_file(self.file_handler.current_file)
            )
        )
    
    def create_run_menu(self, menubar):
        """创建运行菜单"""
        run_menu = menubar.addMenu("运行")
        run_menu.setFont(self.menu_bar_font)
        
        run_action = QAction("运行程序", self)
        run_action.setShortcut("Ctrl+R")
        run_action.setFont(self.menu_bar_font)
        run_action.triggered.connect(self.run_program)
        run_menu.addAction(run_action)
        
        stop_action = QAction("停止程序", self)
        stop_action.setShortcut("Ctrl+Shift+R")
        stop_action.setFont(self.menu_bar_font)
        stop_action.triggered.connect(self.stop_program)
        run_menu.addAction(stop_action)
    
    def create_help_menu(self, menubar):
        """创建帮助菜单"""
        help_menu = menubar.addMenu("帮助")
        help_menu.setFont(self.menu_bar_font)
        
        about_action = QAction("关于", self)
        about_action.setFont(self.menu_bar_font)
        about_action.triggered.connect(self.show_about)
        help_menu.addAction(about_action)

    def show_find_replace_dialog(self):
        """显示查找替换对话框"""
        if not self.find_replace_dialog:
            self.find_replace_dialog = FindReplaceDialog(self, self.text_area, self.scale_factor)
            # 设置主题
            self.find_replace_dialog.set_theme(self.theme_manager.current_theme)
        else:
            # 如果对话框已存在，更新缩放因子
            self.find_replace_dialog.update_scale(self.scale_factor)
        
        self.find_replace_dialog.show()
        self.find_replace_dialog.raise_()
        self.find_replace_dialog.activateWindow()
    
    def open_folder(self):
        """打开文件夹"""
        folder_path = QFileDialog.getExistingDirectory(
            self, 
            "选择文件夹", 
            "", 
            QFileDialog.ShowDirsOnly | QFileDialog.DontResolveSymlinks
        )
        
        if folder_path:
            self.file_browser.set_root_path(folder_path)
            self.statusbar.showMessage(f"已打开文件夹: {folder_path}")
    
    def open_file_from_path(self, file_path):
        """从指定路径打开文件"""
        if os.path.isfile(file_path):
            success, message = self.file_handler.open_file_with_encoding(file_path)
            if success:
                self.statusbar.showMessage(message)
                self.setWindowTitle(f"代码阅读器 - {os.path.basename(file_path)}")
                self.update_compile_button()
                
                # 设置语法高亮
                self.setup_highlighter(file_path)
                
                # 清空输出区域
                self.output_area.clear()
                
                # 检查是否有对应的可执行文件
                executable_path = self.compiler.get_output_path(file_path)
                if os.path.exists(executable_path):
                    self.executable_path = executable_path
                    self.run_btn.setEnabled(True)
                    self.run_btn_toolbar.setEnabled(True)
                else:
                    self.run_btn.setEnabled(False)
                    self.run_btn_toolbar.setEnabled(False)
            else:
                QMessageBox.critical(self, "错误", message)
    
    def toggle_file_browser(self):
        """切换文件浏览器显示/隐藏"""
        if self.file_browser.isVisible():
            self.file_browser.hide()
        else:
            self.file_browser.show()
    
    def create_statusbar(self):
        """创建状态栏"""
        self.statusbar = create_status_bar(self, self.status_bar_font)
        self.setStatusBar(self.statusbar)
        
        # 添加永久部件显示字符数和行数
        self.stats_label = QLabel("")
        self.stats_label.setFont(self.status_bar_font)
        self.statusbar.addPermanentWidget(self.stats_label)
        
        # 连接文本改变的信号来更新统计信息
        self.text_area.textChanged.connect(self.update_stats)
        # 初始更新
        self.update_stats()
    
    def update_stats(self):
        """更新字符和行数统计"""
        update_text_stats(self.text_area, self.stats_label)
    
    def update_compile_button(self):
        """更新编译按钮状态"""
        can_compile = self.compiler.can_compile(self.file_handler.current_file)
        self.compile_btn.setEnabled(can_compile)
    
    def compile_current_file(self):
        """编译当前文件"""
        if not self.file_handler.current_file:
            QMessageBox.warning(self, "警告", "请先打开一个C/C++文件")
            return
        
        # 先保存文件
        success, message = self.file_handler.save_file(self)
        if not success:
            QMessageBox.critical(self, "错误", message)
            return
        
        # 禁用编译按钮
        self.compile_btn.setEnabled(False)
        self.statusbar.showMessage("正在编译...")
        
        # 清空输出区域
        self.output_area.clear()
        self.append_output("正在编译...\n")
        
        # 开始编译
        result_message = self.compiler.compile_file(
            self.file_handler.current_file, 
            self.on_compilation_finished
        )
        
        if result_message:
            self.statusbar.showMessage(result_message)
    
    def on_compilation_finished(self, success, message):
        """编译完成回调"""
        # 重新启用编译按钮
        self.update_compile_button()
        
        if success:
            self.statusbar.showMessage("编译成功")
            self.append_output("编译成功！\n")
            self.append_output(f"输出文件: {message.split('输出文件: ')[-1]}\n\n")
            
            # 启用运行按钮
            self.run_btn.setEnabled(True)
            self.run_btn_toolbar.setEnabled(True)
            
            # 保存可执行文件路径
            self.executable_path = self.compiler.get_output_path(self.file_handler.current_file)
        else:
            self.statusbar.showMessage("编译失败")
            self.append_output("编译失败！\n")
            self.append_output(f"错误信息:\n{message}\n")
            
            # 禁用运行按钮
            self.run_btn.setEnabled(False)
            self.run_btn_toolbar.setEnabled(False)
    
    def run_program(self):
        """运行编译后的程序"""
        if not hasattr(self, 'executable_path') or not self.executable_path:
            QMessageBox.warning(self, "警告", "没有可执行文件，请先编译程序")
            return
        
        if not os.path.exists(self.executable_path):
            QMessageBox.warning(self, "警告", "可执行文件不存在，请重新编译")
            return
        
        # 更新按钮状态
        self.run_btn.setEnabled(False)
        self.run_btn_toolbar.setEnabled(False)
        self.stop_btn.setEnabled(True)
        self.stop_btn_toolbar.setEnabled(True)
        
        # 清空输出区域
        self.output_area.clear()
        self.append_output(f"正在运行: {os.path.basename(self.executable_path)}\n")
        self.append_output("-" * 50 + "\n")
        
        # 启动进程
        self.process.start(self.executable_path)
        
        if not self.process.waitForStarted():
            self.append_output("启动程序失败！\n")
            self.run_btn.setEnabled(True)
            self.run_btn_toolbar.setEnabled(True)
            self.stop_btn.setEnabled(False)
            self.stop_btn_toolbar.setEnabled(False)
    
    def stop_program(self):
        """停止运行的程序"""
        if self.process.state() == QProcess.Running:
            self.process.kill()
            self.append_output("\n程序已被终止\n")
        
        # 更新按钮状态
        self.run_btn.setEnabled(True)
        self.run_btn_toolbar.setEnabled(True)
        self.stop_btn.setEnabled(False)
        self.stop_btn_toolbar.setEnabled(False)
    
    def read_output(self):
        """读取程序的标准输出"""
        data = self.process.readAllStandardOutput()
        text = data.data().decode('utf-8', errors='ignore')
        self.append_output(text)
    
    def read_error(self):
        """读取程序的错误输出"""
        data = self.process.readAllStandardError()
        text = data.data().decode('utf-8', errors='ignore')
        self.append_output(text, is_error=True)
    
    def process_finished(self, exit_code, exit_status):
        """程序运行结束"""
        self.append_output(f"\n程序运行结束，退出码: {exit_code}\n")
        
        # 更新按钮状态
        self.run_btn.setEnabled(True)
        self.run_btn_toolbar.setEnabled(True)
        self.stop_btn.setEnabled(False)
        self.stop_btn_toolbar.setEnabled(False)
    
    def append_output(self, text, is_error=False):
        """向输出区域添加文本"""
        cursor = self.output_area.textCursor()
        cursor.movePosition(QTextCursor.End)
        
        # 设置文本颜色
        if is_error:
            self.output_area.setTextColor(QColor(200, 0, 0))  # 红色表示错误
        else:
            if self.theme_manager.current_theme == "light":
                self.output_area.setTextColor(QColor(0, 0, 0))  # 黑色
            else:
                self.output_area.setTextColor(QColor(220, 220, 220))  # 浅灰色
        
        # 插入文本
        self.output_area.setTextCursor(cursor)
        self.output_area.insertPlainText(text)
        
        # 滚动到底部
        cursor.movePosition(QTextCursor.End)
        self.output_area.setTextCursor(cursor)
    
    def clear_output(self):
        """清空输出区域"""
        self.output_area.clear()
    
    def new_file(self):
        """创建新文件"""
        title = self.file_handler.new_file()
        self.setWindowTitle(f"代码阅读器 - {title}")
        self.statusbar.showMessage("已创建新文件")
        self.update_compile_button()
        
        # 清空输出区域
        self.output_area.clear()
        
        # 禁用运行按钮
        self.run_btn.setEnabled(False)
        self.run_btn_toolbar.setEnabled(False)
        
        # 移除语法高亮
        if self.highlighter:
            self.highlighter.setDocument(None)
            self.highlighter.deleteLater()
            self.highlighter = None
    
    def open_file(self):
        """打开文件"""
        file_path = self.file_handler.open_file(self)
        if file_path:
            success, message = self.file_handler.open_file_with_encoding(file_path)
            if success:
                self.statusbar.showMessage(message)
                self.setWindowTitle(f"代码阅读器 - {os.path.basename(file_path)}")
                self.update_compile_button()
                
                # 设置语法高亮
                self.setup_highlighter(file_path)
                
                # 清空输出区域
                self.output_area.clear()
                
                # 检查是否有对应的可执行文件
                executable_path = self.compiler.get_output_path(file_path)
                if os.path.exists(executable_path):
                    self.executable_path = executable_path
                    self.run_btn.setEnabled(True)
                    self.run_btn_toolbar.setEnabled(True)
                else:
                    self.run_btn.setEnabled(False)
                    self.run_btn_toolbar.setEnabled(False)
            else:
                QMessageBox.critical(self, "错误", message)
    
    def save_file(self):
        """保存文件"""
        success, message = self.file_handler.save_file(self)
        if success:
            self.statusbar.showMessage(message)
            if self.file_handler.current_file:
                self.setWindowTitle(f"代码阅读器 - {os.path.basename(self.file_handler.current_file)}")
        else:
            QMessageBox.critical(self, "错误", message)
    
    def save_as_file(self):
        """另存为文件"""
        file_path, _ = QFileDialog.getSaveFileName(
            self, 
            "另存为", 
            "", 
            "代码文件 (*.c *.cpp *.h *.hpp *.py *.java *.js *.html *.css);;文本文件 (*.txt);;所有文件 (*)"
        )
        if file_path:
            success, message = self.file_handler.save_as_file_with_path(self, file_path)
            if success:
                self.statusbar.showMessage(message)
                self.setWindowTitle(f"代码阅读器 - {os.path.basename(file_path)}")
                
                # 设置语法高亮
                self.setup_highlighter(file_path)
            elif message:  # 只有当有错误消息时才显示
                QMessageBox.critical(self, "错误", message)
    
    def set_scale_factor(self, factor):
        """设置缩放因子"""
        self.scale_factor = factor
        
        # 更新各组件字体大小
        self.menu_bar_font_size = int(10 * self.scale_factor)
        self.tool_bar_font_size = int(10 * self.scale_factor)
        self.status_bar_font_size = int(9 * self.scale_factor)
        self.output_font_size = int(12 * self.scale_factor)  # 输出区域字体大小
        self.file_browser_font_size = int(10 * self.scale_factor)  # 文件浏览器字体大小
        
        self.menu_bar_font.setPointSize(self.menu_bar_font_size)
        self.tool_bar_font.setPointSize(self.tool_bar_font_size)
        self.status_bar_font.setPointSize(self.status_bar_font_size)
        self.output_font.setPointSize(self.output_font_size)  # 更新输出区域字体
        self.file_browser_font.setPointSize(self.file_browser_font_size)  # 更新文件浏览器字体
        
        # 重新应用菜单栏字体
        self.menuBar().setFont(self.menu_bar_font)
        for action in self.menuBar().actions():
            menu = action.menu()
            if menu:
                menu.setFont(self.menu_bar_font)
                for sub_action in menu.actions():
                    sub_action.setFont(self.menu_bar_font)
                    sub_menu = sub_action.menu()
                    if sub_menu:
                        sub_menu.setFont(self.menu_bar_font)
                        for sub_sub_action in sub_menu.actions():
                            sub_sub_action.setFont(self.menu_bar_font)
        
        # 重新应用工具栏字体
        toolbar = self.findChild(QToolBar)
        if toolbar:
            for widget in toolbar.findChildren(QWidget):
                if isinstance(widget, (QPushButton, QLabel, QComboBox)):
                    widget.setFont(self.tool_bar_font)
        
        # 重新应用状态栏字体
        self.statusbar.setFont(self.status_bar_font)
        self.stats_label.setFont(self.status_bar_font)
        
        # 更新输出区域字体
        if hasattr(self, 'output_area'):
            self.output_area.setFont(self.output_font)
        
        # 更新输出区域标题字体
        if hasattr(self, 'output_title'):
            self.output_title.setFont(self.tool_bar_font)
        
        # 更新输出区域按钮字体
        if hasattr(self, 'run_btn'):
            self.run_btn.setFont(self.tool_bar_font)
        if hasattr(self, 'stop_btn'):
            self.stop_btn.setFont(self.tool_bar_font)
        if hasattr(self, 'clear_output_btn'):
            self.clear_output_btn.setFont(self.tool_bar_font)
        
        # 更新文件浏览器字体
        if hasattr(self, 'file_browser'):
            self.file_browser.set_font(self.file_browser_font)
        
        # 更新查找替换对话框缩放
        if hasattr(self, 'find_replace_dialog') and self.find_replace_dialog:
            self.find_replace_dialog.update_scale(self.scale_factor)
        
        # 更新工具栏信息标签
        if hasattr(self, 'info_label'):
            self.info_label.setText(f"缩放: {self.scale_factor}倍 | 主题: {self.theme_manager.current_theme}")
        
        # 更新状态栏
        self.update_statusbar()
        
    def set_theme(self, theme):
        """设置主题"""
        self.theme_manager.apply_theme(self, theme)
        
        # 更新文本区域样式
        text_style = self.theme_manager.get_text_edit_style(theme)
        self.text_area.setStyleSheet(text_style)
        
        # 更新输出区域样式
        if theme == "light":
            self.output_area.setStyleSheet("""
                QTextEdit {
                    background-color: #f8f9fa;
                    color: #2c3e50;
                    border: 1px solid #bdc3c7;
                    border-radius: 3px;
                    padding: 8px;
                }
            """)
            self.output_title.setStyleSheet("""
                QLabel {
                    font-weight: bold;
                    color: #2c3e50;
                    padding: 5px;
                    background-color: #ecf0f1;
                    border-radius: 3px;
                }
            """)
        else:
            self.output_area.setStyleSheet("""
                QTextEdit {
                    background-color: #1e1e1e;
                    color: #e0e0e0;
                    border: 1px solid #555555;
                    border-radius: 3px;
                    padding: 8px;
                }
            """)
            self.output_title.setStyleSheet("""
                QLabel {
                    font-weight: bold;
                    color: #e0e0e0;
                    padding: 5px;
                    background-color: #3c3c3c;
                    border-radius: 3px;
                }
            """)
        
        # 更新文件浏览器主题
        if hasattr(self, 'file_browser'):
            self.file_browser.set_theme(theme)
        
        # 更新查找替换对话框主题
        if self.find_replace_dialog:
            self.find_replace_dialog.set_theme(theme)
        
        # 更新工具栏信息标签
        if hasattr(self, 'info_label'):
            self.info_label.setText(f"缩放: {self.scale_factor}倍 | 主题: {theme}")
        
        self.update_statusbar()
    
    def set_encoding(self, encoding):
        """设置编码"""
        self.file_handler.file_encoding = encoding
        self.update_statusbar()
    
    def update_statusbar(self):
        """更新状态栏信息"""
        encoding = self.file_handler.file_encoding
        font_family = self.current_font.family()
        font_size = self.current_font.pointSize()
        theme = self.theme_manager.current_theme
        
        self.statusbar.showMessage(
            f"缩放: {self.scale_factor}倍 | 编码: {encoding} | "
            f"字体: {font_family}, {font_size}号 | 主题: {theme}"
        )
    
    def show_about(self):
        """显示关于对话框"""
        dialog = AboutDialog(self)
        dialog.exec()