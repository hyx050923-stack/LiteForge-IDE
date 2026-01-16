import sys
import os
from PySide6.QtWidgets import QApplication
from PySide6.QtGui import QIcon
from ui.main_window import TextReader

def main():
    app = QApplication(sys.argv)
    
    # 设置应用程序属性
    app.setApplicationName("代码编辑器")
    app.setWindowIcon(QIcon("resource/Icon/logo.png"))
    app.setApplicationVersion("1.4")
    app.setOrganizationName("MyCompany")
    
    # 接收命令行参数
    file_path = sys.argv[1] if len(sys.argv) > 1 else None
    window = TextReader(file_path)
    window.show()
    
    sys.exit(app.exec())

if __name__ == "__main__":
    main()