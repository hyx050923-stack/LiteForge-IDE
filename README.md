# LiteForge IDE

<p align="center">
  <img src="resource/Icon/logo.png" alt="LiteForge IDE Logo" width="128" height="128">
</p>

<p align="center">
  <b>一个基于 Python 和 PySide6 构建的轻量级 C/C++ 代码编辑器与编译器</b>
</p>

<p align="center">
  <a href="#-功能特性">功能特性</a> •
  <a href="#-环境要求">环境要求</a> •
  <a href="#-快速开始">快速开始</a> •
  <a href="#-快捷键">快捷键</a> •
  <a href="#-项目结构">项目结构</a>
</p>

---

## 📖 简介

**LiteForge IDE** 是一款专注于简洁体验的代码阅读与开发工具。它旨在为开发者提供一个无需复杂配置即可快速编写、阅读、编译和运行 C/C++ 代码的环境。

虽然轻量，但它具备了现代编辑器的核心功能：语法高亮、多主题切换、智能文件管理以及开箱即用的编译构建系统。LiteForge 基于 PySide6 (Qt for Python) 开发，具有优秀的跨平台兼容性。

## ✨ 功能特性

* **⚡ 轻量级启动**：秒级启动，极低的资源占用，专注于代码本身。
* **🎨 现代化界面**：
    * 内置 **浅色 (Light)** 和 **深色 (Dark)** 两套精美主题。
    * 支持界面整体缩放（0.75x - 2.0x），适应不同分辨率屏幕。
    * 可自定义字体大小和类型。
* **🛠 C/C++ 开发流**：
    * **智能编译**：自动检测系统编译器（Windows 下支持 GCC/G++，macOS/Linux 下支持 Clang/GCC）。
    * **一键运行**：集成终端输出面板，支持标准输出 (stdout) 和错误输出 (stderr) 捕获。
    * **语法高亮**：为 C/C++ 关键字、字符串、注释和预处理指令提供色彩支持。
* **📂 文件管理**：
    * 内置左侧文件浏览器，支持快速导航项目目录。
    * 支持多种编码格式（UTF-8, GBK, GB2312, Big5 等），解决中文乱码问题。
    * 支持打开文件或整个文件夹。
* **🔍 搜索与替换**：提供强大的查找和替换功能，支持区分大小写、全字匹配及正则表达式。
* **📝 多格式支持**：除了 C/C++，还支持 Python, Java, JS, HTML, CSS, TXT 等格式的文本编辑。

## ⚙️ 环境要求

在运行 LiteForge IDE 之前，请确保您的环境满足以下要求：

* **Python**: 3.8 或更高版本
* **依赖库**: PySide6
* **编译器 (可选，仅编译功能需要)**:
    * Windows: MinGW (GCC/G++) 或其他添加到 PATH 的 C 编译器
    * macOS/Linux: GCC 或 Clang

## 🚀 快速开始

### 1. 克隆项目

```bash
git clone [https://github.com/YourUsername/LiteForge-IDE.git](https://github.com/YourUsername/LiteForge-IDE.git)
cd LiteForge-IDE