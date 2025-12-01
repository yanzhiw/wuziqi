"""五子棋游戏图形界面"""

import tkinter as tk
from tkinter import messagebox, ttk
from typing import Optional
from .game import WuziqiGame, Player, GameState
from .ai import WuziqiAI


class GameMode:
    """游戏模式"""
    HUMAN_VS_HUMAN = "human_vs_human"
    HUMAN_VS_AI = "human_vs_ai"


class GameSettings:
    """游戏设置"""
    def __init__(self):
        self.mode = GameMode.HUMAN_VS_AI  # 默认人机对战
        self.human_player = Player.BLACK  # 玩家选择的颜色
        self.ai_difficulty = "medium"
        self.ai = None  # AI实例


def show_initial_settings_dialog() -> Optional[GameSettings]:
    """显示初始设置对话框"""
    settings = GameSettings()
    
    dialog = tk.Tk()
    dialog.title("游戏设置")
    dialog.resizable(False, False)
    
    # 创建主容器，使用grid布局以确保按钮始终可见
    main_container = ttk.Frame(dialog)
    main_container.pack(fill=tk.BOTH, expand=True, padx=10, pady=10)
    
    # 创建滚动区域的内容框架
    content_frame = ttk.Frame(main_container)
    content_frame.pack(fill=tk.BOTH, expand=True)
    
    # 游戏模式选择
    mode_frame = ttk.LabelFrame(content_frame, text="游戏模式", padding=10)
    mode_frame.pack(padx=5, pady=5, fill=tk.X)
    
    mode_var = tk.StringVar(value=settings.mode)
    
    ttk.Radiobutton(
        mode_frame,
        text="人人对战",
        variable=mode_var,
        value=GameMode.HUMAN_VS_HUMAN
    ).pack(anchor=tk.W)
    
    ttk.Radiobutton(
        mode_frame,
        text="人机对战",
        variable=mode_var,
        value=GameMode.HUMAN_VS_AI
    ).pack(anchor=tk.W)
    
    # 玩家颜色选择（仅在人机对战模式显示）
    color_frame = ttk.LabelFrame(content_frame, text="选择您的颜色", padding=10)
    color_frame.pack(padx=5, pady=5, fill=tk.X)
    
    color_var = tk.StringVar(value="black")
    
    color_black = ttk.Radiobutton(
        color_frame,
        text="黑棋（先手）",
        variable=color_var,
        value="black"
    )
    color_black.pack(anchor=tk.W)
    
    color_white = ttk.Radiobutton(
        color_frame,
        text="白棋（后手）",
        variable=color_var,
        value="white"
    )
    color_white.pack(anchor=tk.W)
    
    # AI难度选择（仅在人机对战模式显示）
    difficulty_frame = ttk.LabelFrame(content_frame, text="AI难度", padding=10)
    difficulty_frame.pack(padx=5, pady=5, fill=tk.X)
    
    difficulty_var = tk.StringVar(value=settings.ai_difficulty)
    
    difficulties = [
        ("简单", "easy"),
        ("中等", "medium"),
        ("困难", "hard")
    ]
    
    for text, value in difficulties:
        ttk.Radiobutton(
            difficulty_frame,
            text=text,
            variable=difficulty_var,
            value=value
        ).pack(anchor=tk.W)
    
    # 更新颜色和难度选择的可用性
    def update_color_enabled(*args):
        enabled = mode_var.get() == GameMode.HUMAN_VS_AI
        color_black.config(state=tk.NORMAL if enabled else tk.DISABLED)
        color_white.config(state=tk.NORMAL if enabled else tk.DISABLED)
        for widget in difficulty_frame.winfo_children():
            widget.config(state=tk.NORMAL if enabled else tk.DISABLED)
    
    mode_var.trace("w", update_color_enabled)
    update_color_enabled()
    
    # 按钮框架 - 固定在底部
    button_frame = ttk.Frame(main_container)
    button_frame.pack(side=tk.BOTTOM, fill=tk.X, padx=5, pady=10)
    
    result = [None]  # 使用列表来存储结果，因为闭包
    
    def on_ok():
        settings.mode = mode_var.get()
        settings.human_player = Player.BLACK if color_var.get() == "black" else Player.WHITE
        settings.ai_difficulty = difficulty_var.get()
        result[0] = settings
        dialog.destroy()
    
    def on_cancel():
        result[0] = None
        dialog.destroy()
    
    # 创建按钮
    ttk.Button(button_frame, text="开始游戏", command=on_ok, width=12).pack(side=tk.RIGHT, padx=5)
    ttk.Button(button_frame, text="取消", command=on_cancel, width=12).pack(side=tk.RIGHT)
    
    # 设置对话框大小并居中
    dialog.update_idletasks()
    width = 380
    height = 400
    x = (dialog.winfo_screenwidth() // 2) - (width // 2)
    y = (dialog.winfo_screenheight() // 2) - (height // 2)
    dialog.geometry(f"{width}x{height}+{x}+{y}")
    
    # 设置窗口关闭事件
    dialog.protocol("WM_DELETE_WINDOW", on_cancel)
    
    # 运行对话框
    dialog.mainloop()
    
    return result[0]


class WuziqiGUI:
    """五子棋图形界面类"""
    
    CELL_SIZE = 30  # 格子大小（像素）
    BOARD_MARGIN = 30  # 棋盘边距
    STONE_RADIUS = 12  # 棋子半径
    
    def __init__(self, master: tk.Tk, settings: GameSettings):
        """初始化界面
        
        Args:
            master: Tkinter 根窗口
            settings: 游戏设置
        """
        self.master = master
        self.master.title("五子棋")
        self.master.resizable(False, False)
        
        self.settings = settings
        
        # 初始化游戏
        self.game = WuziqiGame()
        self.canvas_size = (
            self.game.BOARD_SIZE * self.CELL_SIZE + 2 * self.BOARD_MARGIN
        )
        
        # 创建主框架
        self.main_frame = ttk.Frame(master)
        self.main_frame.pack(padx=10, pady=10)
        
        # 创建控制面板
        self.control_frame = ttk.Frame(self.main_frame)
        self.control_frame.pack(side=tk.LEFT, padx=(0, 10), fill=tk.Y)
        
        # 创建信息标签
        self.info_label = ttk.Label(
            self.control_frame,
            text="当前玩家: 黑棋",
            font=("Arial", 12)
        )
        self.info_label.pack(pady=10)
        
        # 创建游戏模式标签
        self.mode_label = ttk.Label(
            self.control_frame,
            text="",
            font=("Arial", 10),
            foreground="gray"
        )
        self.mode_label.pack(pady=5)
        
        # 创建按钮
        self.reset_button = ttk.Button(
            self.control_frame,
            text="重新开始",
            command=self.reset_game
        )
        self.reset_button.pack(pady=5, fill=tk.X)
        
        self.settings_button = ttk.Button(
            self.control_frame,
            text="游戏设置",
            command=self.show_settings_dialog
        )
        self.settings_button.pack(pady=5, fill=tk.X)
        
        self.undo_button = ttk.Button(
            self.control_frame,
            text="悔棋",
            command=self.undo_move
        )
        self.undo_button.pack(pady=5, fill=tk.X)
        
        # 创建画布
        self.canvas = tk.Canvas(
            self.main_frame,
            width=self.canvas_size,
            height=self.canvas_size,
            bg="#DEB887"  # 木板色
        )
        self.canvas.pack()
        
        # 绑定鼠标点击事件
        self.canvas.bind("<Button-1>", self.on_click)
        
        # 初始化AI（如果选择人机对战）
        if self.settings.mode == GameMode.HUMAN_VS_AI:
            ai_player = Player.WHITE if self.settings.human_player == Player.BLACK else Player.BLACK
            self.settings.ai = WuziqiAI(ai_player, self.settings.ai_difficulty)
        
        # 绘制棋盘
        self.draw_board()
        
        # 更新界面
        self.update_display()
        
        # 如果AI先手，自动下棋
        self.check_ai_turn()
    
    def show_settings_dialog(self):
        """显示游戏设置对话框"""
        dialog = tk.Toplevel(self.master)
        dialog.title("游戏设置")
        dialog.resizable(False, False)
        dialog.transient(self.master)
        dialog.grab_set()
        
        # 创建主容器
        main_container = ttk.Frame(dialog)
        main_container.pack(fill=tk.BOTH, expand=True, padx=10, pady=10)
        
        # 内容框架
        content_frame = ttk.Frame(main_container)
        content_frame.pack(fill=tk.BOTH, expand=True)
        
        # 游戏模式选择
        mode_frame = ttk.LabelFrame(content_frame, text="游戏模式", padding=10)
        mode_frame.pack(padx=5, pady=5, fill=tk.X)
        
        mode_var = tk.StringVar(value=self.settings.mode)
        
        ttk.Radiobutton(
            mode_frame,
            text="人人对战",
            variable=mode_var,
            value=GameMode.HUMAN_VS_HUMAN
        ).pack(anchor=tk.W)
        
        ttk.Radiobutton(
            mode_frame,
            text="人机对战",
            variable=mode_var,
            value=GameMode.HUMAN_VS_AI
        ).pack(anchor=tk.W)
        
        # 玩家颜色选择（仅在人机对战模式显示）
        color_frame = ttk.LabelFrame(content_frame, text="选择您的颜色", padding=10)
        color_frame.pack(padx=5, pady=5, fill=tk.X)
        
        color_var = tk.StringVar(
            value="black" if self.settings.human_player == Player.BLACK else "white"
        )
        
        color_black = ttk.Radiobutton(
            color_frame,
            text="黑棋（先手）",
            variable=color_var,
            value="black"
        )
        color_black.pack(anchor=tk.W)
        
        color_white = ttk.Radiobutton(
            color_frame,
            text="白棋（后手）",
            variable=color_var,
            value="white"
        )
        color_white.pack(anchor=tk.W)
        
        # AI难度选择（仅在人机对战模式显示）
        difficulty_frame = ttk.LabelFrame(content_frame, text="AI难度", padding=10)
        difficulty_frame.pack(padx=5, pady=5, fill=tk.X)
        
        difficulty_var = tk.StringVar(value=self.settings.ai_difficulty)
        
        difficulties = [
            ("简单", "easy"),
            ("中等", "medium"),
            ("困难", "hard")
        ]
        
        for text, value in difficulties:
            ttk.Radiobutton(
                difficulty_frame,
                text=text,
                variable=difficulty_var,
                value=value
            ).pack(anchor=tk.W)
        
        # 更新颜色和难度选择的可用性
        def update_color_enabled(*args):
            enabled = mode_var.get() == GameMode.HUMAN_VS_AI
            color_black.config(state=tk.NORMAL if enabled else tk.DISABLED)
            color_white.config(state=tk.NORMAL if enabled else tk.DISABLED)
            for widget in difficulty_frame.winfo_children():
                widget.config(state=tk.NORMAL if enabled else tk.DISABLED)
        
        mode_var.trace("w", update_color_enabled)
        update_color_enabled()
        
        # 按钮框架 - 固定在底部
        button_frame = ttk.Frame(main_container)
        button_frame.pack(side=tk.BOTTOM, fill=tk.X, padx=5, pady=10)
        
        def on_ok():
            self.settings.mode = mode_var.get()
            self.settings.human_player = Player.BLACK if color_var.get() == "black" else Player.WHITE
            self.settings.ai_difficulty = difficulty_var.get()
            
            # 重新初始化AI
            if self.settings.mode == GameMode.HUMAN_VS_AI:
                ai_player = Player.WHITE if self.settings.human_player == Player.BLACK else Player.BLACK
                self.settings.ai = WuziqiAI(ai_player, self.settings.ai_difficulty)
            else:
                self.settings.ai = None
            
            dialog.destroy()
            
            # 重置游戏
            self.reset_game()
        
        # 设置对话框大小并居中
        dialog.update_idletasks()
        width = 380
        height = 400
        x = (dialog.winfo_screenwidth() // 2) - (width // 2)
        y = (dialog.winfo_screenheight() // 2) - (height // 2)
        dialog.geometry(f"{width}x{height}+{x}+{y}")
        
        ttk.Button(button_frame, text="确定", command=on_ok, width=12).pack(side=tk.RIGHT, padx=5)
        ttk.Button(button_frame, text="取消", command=dialog.destroy, width=12).pack(side=tk.RIGHT)
    
    def draw_board(self):
        """绘制棋盘"""
        self.canvas.delete("all")
        
        # 绘制网格线
        for i in range(self.game.BOARD_SIZE):
            # 横线
            y = self.BOARD_MARGIN + i * self.CELL_SIZE
            self.canvas.create_line(
                self.BOARD_MARGIN, y,
                self.BOARD_MARGIN + (self.game.BOARD_SIZE - 1) * self.CELL_SIZE, y,
                fill="black", width=1
            )
            # 竖线
            x = self.BOARD_MARGIN + i * self.CELL_SIZE
            self.canvas.create_line(
                x, self.BOARD_MARGIN,
                x, self.BOARD_MARGIN + (self.game.BOARD_SIZE - 1) * self.CELL_SIZE,
                fill="black", width=1
            )
        
        # 绘制天元和星位
        star_positions = [
            (3, 3), (3, 11), (11, 3), (11, 11), (7, 7)
        ]
        for row, col in star_positions:
            x = self.BOARD_MARGIN + col * self.CELL_SIZE
            y = self.BOARD_MARGIN + row * self.CELL_SIZE
            self.canvas.create_oval(
                x - 3, y - 3, x + 3, y + 3,
                fill="black"
            )
    
    def draw_stones(self):
        """绘制所有棋子"""
        board = self.game.get_board()
        for row in range(self.game.BOARD_SIZE):
            for col in range(self.game.BOARD_SIZE):
                player = board[row][col]
                if player != Player.EMPTY:
                    x = self.BOARD_MARGIN + col * self.CELL_SIZE
                    y = self.BOARD_MARGIN + row * self.CELL_SIZE
                    
                    color = "black" if player == Player.BLACK else "white"
                    outline = "black"
                    
                    self.canvas.create_oval(
                        x - self.STONE_RADIUS,
                        y - self.STONE_RADIUS,
                        x + self.STONE_RADIUS,
                        y + self.STONE_RADIUS,
                        fill=color,
                        outline=outline,
                        width=2
                    )
    
    def get_board_position(self, event) -> Optional[tuple]:
        """将鼠标坐标转换为棋盘坐标
        
        Args:
            event: 鼠标事件
            
        Returns:
            (row, col) 或 None
        """
        # 计算点击位置相对于棋盘左上角的偏移
        x = event.x - self.BOARD_MARGIN
        y = event.y - self.BOARD_MARGIN
        
        # 转换为格子坐标
        col = round(x / self.CELL_SIZE)
        row = round(y / self.CELL_SIZE)
        
        # 检查是否在有效范围内
        if (0 <= row < self.game.BOARD_SIZE and 
            0 <= col < self.game.BOARD_SIZE):
            return (row, col)
        return None
    
    def is_human_turn(self) -> bool:
        """检查是否是玩家的回合"""
        if self.settings.mode == GameMode.HUMAN_VS_HUMAN:
            return True
        return self.game.current_player == self.settings.human_player
    
    def on_click(self, event):
        """处理鼠标点击事件"""
        if self.game.is_game_over():
            return
        
        # 人机对战模式下，检查是否是玩家的回合
        if not self.is_human_turn():
            messagebox.showinfo("提示", "请等待AI下棋...")
            return
        
        pos = self.get_board_position(event)
        if pos is None:
            return
        
        row, col = pos
        
        # 尝试落子
        if self.game.make_move(row, col):
            self.update_display()
            
            # 检查游戏是否结束
            if self.game.is_game_over():
                self.show_game_over()
            else:
                # 检查是否需要AI下棋
                self.check_ai_turn()
    
    def check_ai_turn(self):
        """检查并执行AI下棋"""
        if (self.settings.mode == GameMode.HUMAN_VS_AI and 
            not self.game.is_game_over() and 
            not self.is_human_turn() and
            self.settings.ai):
            
            # 延迟一下，让界面更新
            self.master.after(300, self.ai_make_move)
    
    def ai_make_move(self):
        """AI下棋"""
        if not self.settings.ai or self.game.is_game_over():
            return
        
        # 获取AI的最佳移动
        move = self.settings.ai.get_best_move(self.game)
        
        if move:
            row, col = move
            if self.game.make_move(row, col):
                self.update_display()
                
                # 检查游戏是否结束
                if self.game.is_game_over():
                    self.show_game_over()
    
    def show_game_over(self):
        """显示游戏结束对话框"""
        if self.game.game_state == GameState.BLACK_WIN:
            message = "黑棋获胜！"
        elif self.game.game_state == GameState.WHITE_WIN:
            message = "白棋获胜！"
        else:
            message = "平局！"
        
        # 人机对战模式下，显示更详细的信息
        if self.settings.mode == GameMode.HUMAN_VS_AI:
            winner = self.game.game_state == (GameState.BLACK_WIN if self.settings.human_player == Player.BLACK else GameState.WHITE_WIN)
            if winner:
                message = f"恭喜！{message}"
            else:
                message = f"AI获胜！{message}"
        
        result = messagebox.askyesno("游戏结束", f"{message}\n是否重新开始？")
        if result:
            self.reset_game()
    
    def update_display(self):
        """更新界面显示"""
        # 更新信息标签
        if self.game.is_game_over():
            if self.game.game_state == GameState.BLACK_WIN:
                text = "游戏结束：黑棋获胜！"
            elif self.game.game_state == GameState.WHITE_WIN:
                text = "游戏结束：白棋获胜！"
            else:
                text = "游戏结束：平局！"
        else:
            player_name = "黑棋" if self.game.current_player == Player.BLACK else "白棋"
            
            # 人机对战模式下，显示更详细的信息
            if self.settings.mode == GameMode.HUMAN_VS_AI:
                if self.is_human_turn():
                    text = f"您的回合: {player_name}"
                else:
                    text = f"AI思考中: {player_name}"
            else:
                text = f"当前玩家: {player_name}"
        
        self.info_label.config(text=text)
        
        # 更新游戏模式标签
        if self.settings.mode == GameMode.HUMAN_VS_AI:
            human_color = "黑棋" if self.settings.human_player == Player.BLACK else "白棋"
            difficulty_name = {"easy": "简单", "medium": "中等", "hard": "困难"}[self.settings.ai_difficulty]
            self.mode_label.config(text=f"模式: 人机对战 ({human_color} vs AI-{difficulty_name})")
        else:
            self.mode_label.config(text="模式: 人人对战")
        
        # 重新绘制棋盘和棋子
        self.draw_board()
        self.draw_stones()
    
    def reset_game(self):
        """重置游戏"""
        self.game.reset()
        
        # 重新初始化AI（如果选择人机对战）
        if self.settings.mode == GameMode.HUMAN_VS_AI:
            ai_player = Player.WHITE if self.settings.human_player == Player.BLACK else Player.BLACK
            self.settings.ai = WuziqiAI(ai_player, self.settings.ai_difficulty)
        
        self.update_display()
        
        # 如果AI先手，自动下棋
        self.check_ai_turn()
    
    def undo_move(self):
        """悔棋"""
        # 人机对战模式下，悔棋需要撤销两步
        if self.settings.mode == GameMode.HUMAN_VS_AI:
            if len(self.game.move_history) < 2:
                messagebox.showinfo("提示", "无法悔棋：至少需要两步才能悔棋")
                return
            
            # 撤销AI的移动
            if not self.game.undo_move():
                messagebox.showinfo("提示", "无法悔棋")
                return
            
            # 撤销玩家的移动
            if not self.game.undo_move():
                messagebox.showinfo("提示", "无法悔棋")
                return
        else:
            if not self.game.undo_move():
                messagebox.showinfo("提示", "无法悔棋：没有可撤销的移动")
                return
        
        self.update_display()


def main():
    """启动图形界面"""
    # 先显示设置对话框
    settings = show_initial_settings_dialog()
    
    if settings is None:
        return  # 用户取消了设置
    
    root = tk.Tk()
    app = WuziqiGUI(root, settings)
    root.mainloop()


if __name__ == "__main__":
    main()
