# Basic Calculator

一个使用 Python `tkinter` 编写的桌面计算器，支持基本四则运算、括号、常见数学函数和本地计算记录。

## 功能

- 加、减、乘、除、取模、整除和幂运算
- 括号与常量：`pi`、`e`、`tau`
- 常见函数：`sin`、`cos`、`tan`、`sqrt`、`ln`、`log`、`abs`、`exp`、`factorial`、`floor`、`ceil`
- 双击历史记录可重新载入表达式
- 历史记录自动保存到程序同目录的 `history.json`，最多保存 100 条
- 使用 AST 白名单解析表达式，不直接执行任意 Python 代码

## 运行环境

- Python 3.10 或更高版本
- Python 自带 `tkinter` 模块（Windows 官方 Python 通常已包含）

## 启动

在 Windows 下可以直接双击目录中的 `start.bat` 启动程序。

也可以在本文件夹打开终端并运行：

```powershell
python calculator.py
```

如果系统同时安装了多个 Python，也可以使用：

```powershell
py calculator.py
```

## 输入示例

```text
(12 + 8) * 3
sqrt(144) + pi
sin(pi / 2)
log(1000) + ln(e)
factorial(5)
```

三角函数使用弧度。除法、平方根、对数等非法输入会显示错误提示，不会让程序退出。

## 图形示例

![计算器截图](picture\picture.png)