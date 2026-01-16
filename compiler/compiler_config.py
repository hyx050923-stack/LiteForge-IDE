import platform
import os

class CompilerConfig:
    """编译器配置类"""
    
    def __init__(self):
        self.system = platform.system().lower()
        self.setup_compilers()
    
    def setup_compilers(self):
        """设置编译器路径"""
        if self.system == "windows":
            self.compilers = {
                "c": "gcc",
                "cpp": "g++"
            }
        elif self.system == "darwin":  # macOS
            self.compilers = {
                "c": "clang",
                "cpp": "clang++"
            }
        else:  # Linux和其他Unix-like系统
            self.compilers = {
                "c": "gcc",
                "cpp": "g++"
            }
    
    def get_compiler(self, file_type):
        """获取编译器命令"""
        if file_type == "c":
            return self.compilers["c"]
        elif file_type in {"cpp", "c_cpp"}:
            return self.compilers["cpp"]
        return None
    
    def check_compiler_available(self, compiler):
        """检查编译器是否可用"""
        try:
            import subprocess
            result = subprocess.run([compiler, "--version"], 
                                  capture_output=True, text=True, timeout=5)
            return result.returncode == 0
        except:
            return False
    
    def get_default_flags(self, file_type):
        """获取默认编译标志"""
        flags = ["-Wall", "-Wextra"]  # 开启警告
        
        if self.system != "windows":
            flags.append("-std=c++17" if file_type == "cpp" else "-std=c11")
        
        return flags