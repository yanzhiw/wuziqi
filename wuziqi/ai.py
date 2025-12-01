"""五子棋AI玩家"""

import random
from enum import Enum
from typing import List, Optional, Tuple

from .game import GameState, Player, WuziqiGame


class WuziqiAI:
    """五子棋AI类"""

    # 棋型评分表
    SCORES = {
        "FIVE": 100000,  # 连五
        "LIVE_FOUR": 10000,  # 活四
        "RUSH_FOUR": 1000,  # 冲四
        "LIVE_THREE": 1000,  # 活三
        "SLEEP_THREE": 100,  # 眠三
        "LIVE_TWO": 100,  # 活二
        "SLEEP_TWO": 10,  # 眠二
    }

    def __init__(self, player: Player, difficulty: str = "medium"):
        """初始化AI

        Args:
            player: AI控制的玩家（BLACK 或 WHITE）
            difficulty: AI难度 ("easy", "medium", "hard")
        """
        self.player = player
        self.difficulty = difficulty
        self.opponent = Player.WHITE if player == Player.BLACK else Player.BLACK

    def get_best_move(self, game: WuziqiGame) -> Optional[Tuple[int, int]]:
        """获取最佳下棋位置

        Args:
            game: 游戏实例

        Returns:
            (row, col) 或 None
        """
        if not game.move_history:
            return (game.BOARD_SIZE // 2, game.BOARD_SIZE // 2)

        if self.difficulty == "easy":
            return self._get_easy_move(game)
        elif self.difficulty == "medium":
            return self._get_medium_move(game)
        else:  # hard
            return self._get_hard_move(game)

    def _get_easy_move(self, game: WuziqiGame) -> Optional[Tuple[int, int]]:
        """简单难度：随机选择评分较高的位置"""
        candidate_moves = self._get_candidate_moves(game, max_candidates=10)
        if not candidate_moves:
            moves = game.get_available_moves()
            return random.choice(moves) if moves else None

        # 选择评分前3的位置，随机选择其中一个
        candidate_moves.sort(key=lambda x: x[2], reverse=True)
        top_moves = candidate_moves[: min(3, len(candidate_moves))]
        return random.choice(top_moves)[:2]

    def _get_medium_move(self, game: WuziqiGame) -> Optional[Tuple[int, int]]:
        """中等难度：选择评分最高的位置，但加入一些随机性"""
        candidate_moves = self._get_candidate_moves(game, max_candidates=15)
        if not candidate_moves:
            moves = game.get_available_moves()
            return random.choice(moves) if moves else None

        candidate_moves.sort(key=lambda x: x[2], reverse=True)

        # 30%概率选择次优位置（增加一些不确定性）
        if len(candidate_moves) > 1 and random.random() < 0.3:
            return candidate_moves[1][:2]

        return candidate_moves[0][:2]

    def _get_hard_move(self, game: WuziqiGame) -> Optional[Tuple[int, int]]:
        """困难难度：使用Minimax算法（带Alpha-Beta剪枝）"""
        candidate_moves = self._get_candidate_moves(game, max_candidates=20)
        if not candidate_moves:
            moves = game.get_available_moves()
            return random.choice(moves) if moves else None

        # 对候选位置进行Minimax评估
        best_move = None
        best_score = float("-inf")

        for row, col, _ in candidate_moves[:10]:  # 只评估评分前10的位置
            # 模拟下棋
            game.board[row][col] = self.player

            # Minimax搜索（深度3）
            score = self._minimax(game, 3, False, float("-inf"), float("inf"))

            # 恢复棋盘
            game.board[row][col] = Player.EMPTY

            if score > best_score:
                best_score = score
                best_move = (row, col)

        return best_move

    def _minimax(
        self,
        game: WuziqiGame,
        depth: int,
        is_maximizing: bool,
        alpha: float,
        beta: float,
    ) -> float:
        """Minimax算法（带Alpha-Beta剪枝）

        Args:
            game: 游戏实例
            depth: 搜索深度
            is_maximizing: 是否是最大化玩家（AI）
            alpha: Alpha值
            beta: Beta值

        Returns:
            评估分数
        """
        # 检查游戏是否结束
        if game.is_game_over():
            if self.player == Player.BLACK:
                if game.game_state == GameState.BLACK_WIN:
                    return 10000
                elif game.game_state == GameState.WHITE_WIN:
                    return -10000
            else:
                if game.game_state == GameState.WHITE_WIN:
                    return 10000
                elif game.game_state == GameState.BLACK_WIN:
                    return -10000

        if depth == 0:
            return self._evaluate_board(game)

        moves = self._get_candidate_moves(game, max_candidates=10)
        if not moves:
            return self._evaluate_board(game)

        if is_maximizing:
            max_eval = float("-inf")
            for row, col, _ in moves[:5]:  # 限制搜索分支
                game.board[row][col] = self.player
                if game.is_game_over() and (
                    (
                        self.player == Player.BLACK
                        and game.game_state == GameState.BLACK_WIN
                    )
                    or (
                        self.player == Player.WHITE
                        and game.game_state == GameState.WHITE_WIN
                    )
                ):
                    game.board[row][col] = Player.EMPTY
                    return 10000
                eval_score = self._minimax(game, depth - 1, False, alpha, beta)
                game.board[row][col] = Player.EMPTY
                max_eval = max(max_eval, eval_score)
                alpha = max(alpha, eval_score)
                if beta <= alpha:
                    break  # Alpha-Beta剪枝
            return max_eval
        else:
            min_eval = float("inf")
            for row, col, _ in moves[:5]:
                game.board[row][col] = self.opponent
                if game.is_game_over() and (
                    (
                        self.opponent == Player.BLACK
                        and game.game_state == GameState.BLACK_WIN
                    )
                    or (
                        self.opponent == Player.WHITE
                        and game.game_state == GameState.WHITE_WIN
                    )
                ):
                    game.board[row][col] = Player.EMPTY
                    return -10000
                eval_score = self._minimax(game, depth - 1, True, alpha, beta)
                game.board[row][col] = Player.EMPTY
                min_eval = min(min_eval, eval_score)
                beta = min(beta, eval_score)
                if beta <= alpha:
                    break
            return min_eval

    def _get_candidate_moves(
        self, game: WuziqiGame, max_candidates: int = 20
    ) -> List[Tuple[int, int, int]]:
        """获取候选移动位置（带评分）

        Args:
            game: 游戏实例
            max_candidates: 最大候选数量

        Returns:
            [(row, col, score), ...] 列表
        """
        moves = []

        # 如果有已有棋子，只在附近搜索
        has_stones = any(
            game.board[row][col] != Player.EMPTY
            for row in range(game.BOARD_SIZE)
            for col in range(game.BOARD_SIZE)
        )

        search_range = 2 if has_stones else game.BOARD_SIZE

        for row in range(game.BOARD_SIZE):
            for col in range(game.BOARD_SIZE):
                if not game.is_valid_move(row, col):
                    continue

                # 如果有棋子，只在附近搜索以提高效率
                if has_stones:
                    near_stone = False
                    for dr in range(-search_range, search_range + 1):
                        for dc in range(-search_range, search_range + 1):
                            r, c = row + dr, col + dc
                            if (
                                0 <= r < game.BOARD_SIZE
                                and 0 <= c < game.BOARD_SIZE
                                and game.board[r][c] != Player.EMPTY
                            ):
                                near_stone = True
                                break
                        if near_stone:
                            break
                    if not near_stone:
                        continue

                # 计算评分
                score = self._evaluate_position(game, row, col)
                moves.append((row, col, score))

        # 按评分排序
        moves.sort(key=lambda x: x[2], reverse=True)
        return moves[:max_candidates]

    def _evaluate_position(self, game: WuziqiGame, row: int, col: int) -> int:
        """评估某个位置的评分

        Args:
            game: 游戏实例
            row: 行坐标
            col: 列坐标

        Returns:
            评分
        """
        score = 0

        # 评估AI下这里
        game.board[row][col] = self.player
        score += self._evaluate_position_for_player(game, row, col, self.player) * 10
        game.board[row][col] = Player.EMPTY

        # 评估对手下这里的威胁
        game.board[row][col] = self.opponent
        score += self._evaluate_position_for_player(game, row, col, self.opponent) * 8
        game.board[row][col] = Player.EMPTY

        return score

    def _evaluate_position_for_player(
        self, game: WuziqiGame, row: int, col: int, player: Player
    ) -> int:
        """评估某个位置对特定玩家的评分

        Args:
            game: 游戏实例
            row: 行坐标
            col: 列坐标
            player: 玩家

        Returns:
            评分
        """
        score = 0
        directions = [(0, 1), (1, 0), (1, 1), (1, -1)]

        for dx, dy in directions:
            pattern = self._get_pattern(game, row, col, dx, dy, player)
            score += self._pattern_score(pattern)

        return score

    def _get_pattern(
        self, game: WuziqiGame, row: int, col: int, dx: int, dy: int, player: Player
    ) -> str:
        """获取某个方向的棋型

        Returns:
            棋型字符串，例如 "XXXX_" 表示四个连子
        """
        pattern = "X"  # 当前位置

        # 正向检查
        for i in range(1, 5):
            r, c = row + dx * i, col + dy * i
            if 0 <= r < game.BOARD_SIZE and 0 <= c < game.BOARD_SIZE:
                if game.board[r][c] == player:
                    pattern += "X"
                elif game.board[r][c] == Player.EMPTY:
                    pattern += "_"
                    break
                else:
                    pattern += "O"  # 对手棋子
                    break
            else:
                pattern += "O"
                break

        # 反向检查
        reverse_pattern = ""
        for i in range(1, 5):
            r, c = row - dx * i, col - dy * i
            if 0 <= r < game.BOARD_SIZE and 0 <= c < game.BOARD_SIZE:
                if game.board[r][c] == player:
                    reverse_pattern = "X" + reverse_pattern
                elif game.board[r][c] == Player.EMPTY:
                    reverse_pattern = "_" + reverse_pattern
                    break
                else:
                    reverse_pattern = "O" + reverse_pattern
                    break
            else:
                reverse_pattern = "O" + reverse_pattern
                break

        return reverse_pattern + pattern

    def _pattern_score(self, pattern: str) -> int:
        """根据棋型计算评分"""
        count_x = pattern.count("X")

        if count_x >= 5:
            return self.SCORES["FIVE"]

        # 检查活四：_XXXX_ 或类似
        if "XXXX_" in pattern or "_XXXX" in pattern or "_XXXX_" in pattern:
            return self.SCORES["LIVE_FOUR"]

        # 检查冲四：OXXXX_ 或 _XXXXO 或 XXXXO
        if pattern.count("X") == 4:
            if pattern.count("_") > 0:
                return self.SCORES["RUSH_FOUR"]

        # 检查活三：_XXX_ 或类似
        if count_x == 3 and pattern.count("_") >= 2:
            if "_XXX_" in pattern or pattern.startswith("_") or pattern.endswith("_"):
                return self.SCORES["LIVE_THREE"]

        # 检查眠三
        if count_x == 3:
            return self.SCORES["SLEEP_THREE"]

        # 检查活二
        if count_x == 2 and pattern.count("_") >= 2:
            return self.SCORES["LIVE_TWO"]

        # 检查眠二
        if count_x == 2:
            return self.SCORES["SLEEP_TWO"]

        return 0

    def _evaluate_board(self, game: WuziqiGame) -> float:
        """评估整个棋盘状态

        Args:
            game: 游戏实例

        Returns:
            评估分数（正数表示对AI有利）
        """
        score = 0

        for row in range(game.BOARD_SIZE):
            for col in range(game.BOARD_SIZE):
                if game.board[row][col] == self.player:
                    score += self._evaluate_position_for_player(
                        game, row, col, self.player
                    )
                elif game.board[row][col] == self.opponent:
                    score -= self._evaluate_position_for_player(
                        game, row, col, self.opponent
                    )

        return score
