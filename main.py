import sys
import os
from PySide6.QtWidgets import QApplication
from PySide6.QtGui import QIcon, QFont
from PySide6.QtCore import Qt
from ui.main_window import TextReader

def main():
    # --- 1. 屏幕适配设置 ---
    
    # 开启自动屏幕缩放因子 (让 Qt 自动读取系统的缩放设置)
    os.environ["QT_AUTO_SCREEN_SCALE_FACTOR"] = "1"
    
    # 【关键调试】: 如果你的屏幕是 2560x1600 但系统缩放没生效，
    # 导致界面特别小，请取消下面这行的注释，强制放大 1.5 倍或 2 倍：
    # os.environ["QT_SCALE_FACTOR"] = "1.5"
    
    # 防止字体在高 DPI 下忽大忽小，强制逻辑 DPI 为 96
    os.environ["QT_FONT_DPI"] = "96"

    app = QApplication(sys.argv)
    
    # --- 2. 移除过时属性 (解决 DeprecationWarning) ---
    # Qt 6 默认已开启高 DPI 支持，不需要再手动 setAttribute
    
    # --- 3. 设置全局字体 (针对 11寸 2K 屏优化) ---
    # 10号字在 11寸高分屏上太小了，建议改为 12 或 13
    # 优先使用微软雅黑/系统无衬线字体
    font = QFont("Microsoft YaHei UI", 13) 
    font.setStyleHint(QFont.SansSerif)
    app.setFont(font)
    
    # 设置应用程序属性
    app.setApplicationName("LiteForge IDE")
    app.setWindowIcon(QIcon("resource/Icon/logo.png"))
    app.setApplicationVersion("1.4")
    app.setOrganizationName("MyCompany")
    
    # 接收命令行参数
    file_path = sys.argv[1] if len(sys.argv) > 1 else None
    
    # 启动主窗口
    window = TextReader(file_path)
    window.show()
    
    sys.exit(app.exec())

if __name__ == "__main__":
    main()