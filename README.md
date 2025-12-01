# 五子棋游戏

一个使用 Python 开发的五子棋游戏，支持图形界面。

## 功能特性

- ✅ 15x15 标准五子棋棋盘
- ✅ 双人对战模式
- ✅ 图形化界面（使用 tkinter）
- ✅ 悔棋功能
- ✅ 胜负判断
- ✅ 游戏状态显示

## 环境要求

- Python >= 3.12
- uv（Python 包管理器）

## 安装与运行

### 1. 初始化项目（已完成）

```bash
uv init
```

### 2. 创建虚拟环境（已完成）

```bash
uv venv
```

### 3. 运行游戏

```bash
uv run python main.py
```

## 游戏规则

1. 黑棋先行，双方轮流落子
2. 在横、竖、斜任意方向连成五子即获胜
3. 可以在游戏过程中使用"悔棋"功能撤销上一步操作
4. 点击"重新开始"可以开始新一局游戏

## 项目结构

```
wuziqi/
├── wuziqi/           # 主包目录
│   ├── __init__.py   # 包初始化文件
│   ├── game.py       # 游戏核心逻辑
│   └── gui.py        # 图形界面
├── main.py           # 主程序入口
├── pyproject.toml    # 项目配置文件
└── README.md         # 项目说明文档
```

## 开发说明

本项目使用 `uv` 管理 Python 环境：

- 所有 Python 脚本使用 `uv run python <script.py>` 运行
- 需要安装新包时使用 `uv pip install <package>`
- 使用 `uv sync` 同步依赖

## 许可证

MIT License

