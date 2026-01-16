import os
import subprocess
import tempfile
from PySide6.QtCore import QThread, Signal
from .compiler_config import CompilerConfig

class CompilationThread(QThread):
    """编译线程"""
    finished = Signal(bool, str)  # 成功标志, 输出信息
    
    def __init__(self, file_path, compiler, flags, output_path):
        super().__init__()
        self.file_path = file_path
        self.compiler = compiler
        self.flags = flags
        self.output_path = output_path
    
    def run(self):
        try:
            # 构建编译命令
            cmd = [self.compiler] + self.flags + [self.file_path, "-o", self.output_path]
            
            # 执行编译
            result = subprocess.run(cmd, capture_output=True, text=True, timeout=30)
            
            if result.returncode == 0:
                self.finished.emit(True, f"编译成功！输出文件: {self.output_path}")
            else:
                error_msg = result.stderr if result.stderr else result.stdout
                self.finished.emit(False, f"编译错误:\n{error_msg}")
                
        except subprocess.TimeoutExpired:
            self.finished.emit(False, "编译超时！")
        except Exception as e:
            self.finished.emit(False, f"编译过程出错: {str(e)}")

class CodeCompiler:
    """代码编译器"""
    
    def __init__(self):
        self.config = CompilerConfig()
        self.compilation_thread = None
    
    def can_compile(self, file_path):
        """检查文件是否可以编译"""
        if not file_path:
            return False
        
        ext = os.path.splitext(file_path)[1].lower()
        return ext in {'.c', '.cpp', '.cc', '.cxx'}
    
    def get_output_path(self, file_path):
        """获取输出文件路径"""
        if not file_path:
            return None
        
        base_name = os.path.splitext(file_path)[0]
        if os.name == 'nt':  # Windows
            return base_name + ".exe"
        else:
            return base_name
    
    def compile_file(self, file_path, on_finished_callback):
        """编译文件"""
        if not self.can_compile(file_path):
            on_finished_callback(False, "不支持编译此文件类型")
            return
        
        # 获取文件类型
        ext = os.path.splitext(file_path)[1].lower()
        file_type = "cpp" if ext in {'.cpp', '.cc', '.cxx'} else "c"
        
        # 获取编译器
        compiler = self.config.get_compiler(file_type)
        if not compiler or not self.config.check_compiler_available(compiler):
            on_finished_callback(False, f"未找到可用的{compiler}编译器")
            return
        
        # 获取输出路径
        output_path = self.get_output_path(file_path)
        
        # 获取编译标志
        flags = self.config.get_default_flags(file_type)
        
        # 在单独的线程中执行编译
        self.compilation_thread = CompilationThread(file_path, compiler, flags, output_path)
        self.compilation_thread.finished.connect(on_finished_callback)
        self.compilation_thread.start()
        
        return f"正在编译 {os.path.basename(file_path)}..."
    
    def stop_compilation(self):
        """停止编译"""
        if self.compilation_thread and self.compilation_thread.isRunning():
            self.compilation_thread.terminate()
            self.compilation_thread.wait()