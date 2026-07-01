"""
游戏状态管理 - 跟踪游戏进程、走法历史、悔棋栈
"""
from ..game.board import Board
from ..game.move_generator import (
    get_legal_moves, get_all_legal_moves,
    is_game_over, pos_to_algebraic, is_move_legal,
)
from ..game.constants import RED, BLACK
from ..ai.search import AISearch
from ..ai.uci_adapter import UCIEngine


class GameSession:
    """管理一局游戏的状态"""

    def __init__(self, game_id: str, ai_search: AISearch, uci_engine: UCIEngine = None):
        self.game_id = game_id
        self.board = Board()
        self.move_history = []  # [(from_pos, to_pos, captured_piece, moving_piece), ...]
        self.ai_search = ai_search
        self.uci_engine = uci_engine
        self.player_color = RED  # 玩家执红
        self.ai_color = BLACK    # AI 执黑
        self.game_over = False
        self.game_result = None

    def get_state(self):
        """获取当前游戏状态"""
        color_name = '红方' if self.board.current_player == RED else '黑方'
        return {
            'game_id': self.game_id,
            'fen': self.board.to_fen(),
            'current_player': self.board.current_player,
            'current_player_name': color_name,
            'player_color': self.player_color,
            'ai_color': self.ai_color,
            'in_check': self.board.is_king_in_check(self.board.current_player),
            'move_count': len(self.move_history),
            'game_over': self.game_over,
            'game_result': self.game_result,
        }

    def make_move(self, from_pos, to_pos):
        """
        玩家走子
        返回 (success, result_dict)
        """
        if self.game_over:
            return False, {'error': '游戏已结束'}

        if self.board.current_player != self.player_color:
            return False, {'error': '请等待 AI 走子'}

        fr, fc = from_pos
        tr, tc = to_pos

        # 检查合法性
        if not is_move_legal(self.board, from_pos, to_pos):
            return False, {'error': '不合法的走法'}

        # 执行走子
        piece = self.board.get_piece(fr, fc)
        captured = self.board.get_piece(tr, tc)
        self.board.set_piece(tr, tc, piece)
        self.board.set_piece(fr, fc, None)
        self.board.current_player = BLACK if self.board.current_player == RED else RED

        self.move_history.append((from_pos, to_pos, captured, piece))

        # 检查游戏是否结束
        over, result = is_game_over(self.board)
        if over:
            self.game_over = True
            self.game_result = result

        return True, {
            'from': pos_to_algebraic(from_pos),
            'to': pos_to_algebraic(to_pos),
            'from_row': fr, 'from_col': fc,
            'to_row': tr, 'to_col': tc,
            'captured': captured[1] if captured else None,
            'in_check': self.board.is_king_in_check(self.board.current_player),
            'game_over': self.game_over,
            'game_result': self.game_result,
        }

    def undo_move(self):
        """
        悔棋（撤销一步）
        如果是 AI 回合，悔两步（玩家一步 + AI 一步）
        """
        if not self.move_history:
            return False, {'error': '没有可以悔棋的步骤'}

        # 如果当前是 AI 回合，需要回退两步（AI + 玩家）
        steps_to_undo = 2 if self.board.current_player == self.player_color else 1
        steps_to_undo = min(steps_to_undo, len(self.move_history))

        undone_moves = []
        for _ in range(steps_to_undo):
            if not self.move_history:
                break
            from_pos, to_pos, captured, piece = self.move_history.pop()
            fr, fc = from_pos
            tr, tc = to_pos
            # 恢复棋子
            self.board.set_piece(fr, fc, piece)
            self.board.set_piece(tr, tc, captured)
            undone_moves.append(pos_to_algebraic(to_pos))

        # 恢复走棋方为玩家
        self.board.current_player = self.player_color
        self.game_over = False
        self.game_result = None

        return True, {
            'undone_count': len(undone_moves),
            'current_player': self.board.current_player,
            'fen': self.board.to_fen(),
        }

    def get_ai_move(self):
        """AI 走子"""
        if self.game_over:
            return False, {'error': '游戏已结束'}

        if self.board.current_player != self.ai_color:
            return False, {'error': '不是 AI 的回合'}

        # 优先使用 UCI 引擎（Pikafish）
        if self.uci_engine and self.uci_engine.is_available():
            fen = self.board.to_fen()
            result = self.uci_engine.get_best_move(fen, movetime=2000)
            if result:
                from_pos, to_pos = result  # 已经是 FEN 坐标
                # 验证走法合法性
                if is_move_legal(self.board, from_pos, to_pos):
                    return self._execute_ai_move(from_pos, to_pos)

        # 使用内置 AI
        move = self.ai_search.search(self.board.copy())
        if move is None:
            return False, {'error': 'AI 无法找到有效走法'}

        return self._execute_ai_move(move[0], move[1])

    def _execute_ai_move(self, from_pos, to_pos):
        """执行 AI 走法"""
        fr, fc = from_pos
        tr, tc = to_pos

        piece = self.board.get_piece(fr, fc)
        captured = self.board.get_piece(tr, tc)

        self.board.set_piece(tr, tc, piece)
        self.board.set_piece(fr, fc, None)
        self.board.current_player = RED if self.board.current_player == BLACK else BLACK

        self.move_history.append((from_pos, to_pos, captured, piece))

        # 检查游戏结束
        over, result = is_game_over(self.board)
        if over:
            self.game_over = True
            self.game_result = result

        return True, {
            'from': pos_to_algebraic(from_pos),
            'to': pos_to_algebraic(to_pos),
            'from_row': fr, 'from_col': fc,
            'to_row': tr, 'to_col': tc,
            'captured': captured[1] if captured else None,
            'ai_stats': self.ai_search.get_stats(),
            'in_check': self.board.is_king_in_check(self.board.current_player),
            'game_over': self.game_over,
            'game_result': self.game_result,
        }

    def get_recommendation(self):
        """获取 AI 推荐走法"""
        if self.game_over:
            return False, {'error': '游戏已结束'}

        # 使用内置 AI 分析
        recs = self.ai_search.get_recommendation(self.board.copy())
        return True, {'recommendations': recs}

    def get_board_state(self):
        """获取棋盘完整状态（用于前端渲染）"""
        pieces = []
        for r in range(10):
            for c in range(9):
                piece = self.board.get_piece(r, c)
                if piece is not None:
                    color, ptype = piece
                    pieces.append({
                        'row': r,
                        'col': c,
                        'color': color,
                        'type': ptype,
                    })

        current_color = self.board.current_player
        legal_moves = []
        # 获取当前玩家的所有合法走法（用于前端高亮）
        all_moves = get_all_legal_moves(self.board, current_color)
        for (fr, fc), (tr, tc) in all_moves:
            legal_moves.append({
                'from_row': fr, 'from_col': fc,
                'to_row': tr, 'to_col': tc,
            })

        return {
            'pieces': pieces,
            'current_player': current_color,
            'legal_moves': legal_moves,
        }
