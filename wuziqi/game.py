"""五子棋游戏核心逻辑"""

from enum import Enum
from typing import Optional, Tuple, List


class Player(Enum):
    """玩家枚举"""
    BLACK = 1  # 黑棋（先手）
    WHITE = 2  # 白棋（后手）
    EMPTY = 0  # 空位


class GameState(Enum):
    """游戏状态枚举"""
    PLAYING = "playing"
    BLACK_WIN = "black_win"
    WHITE_WIN = "white_win"
    DRAW = "draw"


class WuziqiGame:
    """五子棋游戏类"""

    BOARD_SIZE: int = 15  # 15x15 棋盘

    def __init__(self) -> None:
        """初始化游戏"""
        self.board: List[List[Player]] = [[Player.EMPTY for _ in range(self.BOARD_SIZE)]
                     for _ in range(self.BOARD_SIZE)]
        self.current_player: Player = Player.BLACK
        self.game_state: GameState = GameState.PLAYING
        self.move_history: List[Tuple[int, int, Player]] = []  # 记录移动历史

    def reset(self) -> None:
        """重置游戏"""
        self.board = [[Player.EMPTY for _ in range(self.BOARD_SIZE)]
                     for _ in range(self.BOARD_SIZE)]
        self.current_player = Player.BLACK
        self.game_state = GameState.PLAYING
        self.move_history = []

    def is_valid_move(self, row: int, col: int) -> bool:
        """检查移动是否有效"""
        if not (0 <= row < self.BOARD_SIZE and 0 <= col < self.BOARD_SIZE):
            return False
        if self.board[row][col] != Player.EMPTY:
            return False
        if self.game_state != GameState.PLAYING:
            return False
        return True

    def make_move(self, row: int, col: int) -> bool:
        """执行移动

        Args:
            row: 行坐标
            col: 列坐标

        Returns:
            移动是否成功
        """
        if not self.is_valid_move(row, col):
            return False

        self.board[row][col] = self.current_player
        self.move_history.append((row, col, self.current_player))

        # 检查是否获胜
        if self.check_win(row, col):
            self.game_state = GameState.BLACK_WIN if self.current_player == Player.BLACK else GameState.WHITE_WIN
        else:
            # 切换玩家
            self.current_player = Player.WHITE if self.current_player == Player.BLACK else Player.BLACK

        return True

    def undo_move(self, steps: int = 1) -> bool:
        """撤销移动
        
        Args:
            steps: 撤销步数，默认为1
            
        Returns:
            是否成功撤销
        """
        if len(self.move_history) < steps:
            return False

        for _ in range(steps):
            if not self.move_history:
                return False
            
            row, col, player = self.move_history.pop()
            self.board[row][col] = Player.EMPTY

        # 重置游戏状态
        self.game_state = GameState.PLAYING
        # 设置当前玩家为下一个应该下的玩家
        if self.move_history:
            _, _, last_player = self.move_history[-1]
            self.current_player = Player.WHITE if last_player == Player.BLACK else Player.BLACK
        else:
            self.current_player = Player.BLACK

        return True

    def get_last_move(self) -> Optional[Tuple[int, int]]:
        """获取最后一步移动的位置
        
        Returns:
            (row, col) 或 None
        """
        if not self.move_history:
            return None
        row, col, _ = self.move_history[-1]
        return (row, col)

    def check_win(self, row: int, col: int) -> bool:
        """检查是否获胜

        Args:
            row: 最后落子的行坐标
            col: 最后落子的列坐标

        Returns:
            是否获胜
        """
        player = self.board[row][col]
        directions = [
            (0, 1),   # 水平
            (1, 0),   # 垂直
            (1, 1),   # 主对角线
            (1, -1)   # 副对角线
        ]

        for dx, dy in directions:
            count = 1  # 包括当前棋子

            # 正向检查
            for i in range(1, 5):
                new_row, new_col = row + dx * i, col + dy * i
                if (0 <= new_row < self.BOARD_SIZE and
                    0 <= new_col < self.BOARD_SIZE and
                    self.board[new_row][new_col] == player):
                    count += 1
                else:
                    break

            # 反向检查
            for i in range(1, 5):
                new_row, new_col = row - dx * i, col - dy * i
                if (0 <= new_row < self.BOARD_SIZE and
                    0 <= new_col < self.BOARD_SIZE and
                    self.board[new_row][new_col] == player):
                    count += 1
                else:
                    break

            if count >= 5:
                return True

        return False

    def get_available_moves(self) -> List[Tuple[int, int]]:
        """获取所有可用的移动位置"""
        moves = []
        for row in range(self.BOARD_SIZE):
            for col in range(self.BOARD_SIZE):
                if self.is_valid_move(row, col):
                    moves.append((row, col))
        return moves

    def get_board(self) -> List[List[Player]]:
        """获取棋盘状态（只读）"""
        return [row[:] for row in self.board]

    def is_game_over(self) -> bool:
        """检查游戏是否结束"""
        return self.game_state != GameState.PLAYING
