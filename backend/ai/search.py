"""
Alpha-Beta 搜索 + 迭代加深 + 置换表
"""
import time
from .evaluate import evaluate_board
from .transposition import TranspositionTable
from ..game.move_generator import get_all_legal_moves
from ..game.constants import RED, BLACK, PIECE_VALUES


# MVV-LVA 走法排序权重
MVV_LVA = {
    0: 6,  # KING (capturing king is best, but shouldn't happen)
    1: 1,  # ADVISOR
    2: 1,  # ELEPHANT
    3: 3,  # HORSE
    4: 4,  # ROOK
    5: 2,  # CANNON
    6: 0,  # PAWN
}


def _score_move(board, move):
    """对走法打分用于排序（MVV-LVA + 杀手走法启发）"""
    (fr, fc), (tr, tc) = move
    captured = board.get_piece(tr, tc)
    if captured is None:
        return 0
    attacker = board.get_piece(fr, fc)
    if attacker is None:
        return 0
    # Most Valuable Victim - Least Valuable Attacker
    victim_value = MVV_LVA.get(captured[1], 0)
    attacker_value = MVV_LVA.get(attacker[1], 0)
    return victim_value * 10 - attacker_value


def _order_moves(board, moves, tt_best_move=None):
    """对走法排序以提高剪枝效率"""
    scored_moves = []
    for move in moves:
        score = _score_move(board, move)
        # 如果置换表中有最佳走法，优先搜索
        if tt_best_move is not None and move == tt_best_move:
            score = 10000
        scored_moves.append((score, move))

    # 按分数从高到低排序
    scored_moves.sort(key=lambda x: x[0], reverse=True)
    return [move for _, move in scored_moves]


class AISearch:
    """AI 搜索引擎"""

    def __init__(self, max_depth=4, time_limit=3.0):
        self.max_depth = max_depth
        self.time_limit = time_limit
        self.tt = TranspositionTable(size_mb=32)
        self.nodes_searched = 0
        self.start_time = 0
        self.time_up = False
        self.killer_moves = [[None, None] for _ in range(max_depth + 1)]
        self.best_move_found = None

    def search(self, board):
        """
        对当前局面进行搜索，返回最佳走法
        使用迭代加深搜索
        """
        self.nodes_searched = 0
        self.start_time = time.time()
        self.time_up = False
        self.killer_moves = [[None, None] for _ in range(self.max_depth + 1)]

        color = board.current_player
        best_move = None

        # 迭代加深
        for depth in range(1, self.max_depth + 1):
            if self.time_up:
                break

            if color == RED:
                best_score, best_move_at_depth = self._alpha_beta(
                    board, depth, -999999, 999999, True
                )
            else:
                best_score, best_move_at_depth = self._alpha_beta(
                    board, depth, -999999, 999999, False
                )

            if not self.time_up and best_move_at_depth is not None:
                best_move = best_move_at_depth
                self.best_move_found = best_move

        # 如果迭代加深没有找到走法，用深度1搜索
        if best_move is None:
            if color == RED:
                _, best_move = self._alpha_beta(
                    board, 1, -999999, 999999, True
                )
            else:
                _, best_move = self._alpha_beta(
                    board, 1, -999999, 999999, False
                )

        return best_move

    def _alpha_beta(self, board, depth, alpha, beta, is_maximizing):
        """Alpha-Beta 剪枝搜索"""
        # 检查时间限制
        if self.nodes_searched % 1024 == 0:
            elapsed = time.time() - self.start_time
            if elapsed >= self.time_limit:
                self.time_up = True
                return 0, None

        if self.time_up:
            return 0, None

        self.nodes_searched += 1

        # 终止条件
        if depth == 0:
            return evaluate_board(board), None

        color = board.current_player
        moves = get_all_legal_moves(board, color)

        # 无合法走法 = 将死或困毙
        if not moves:
            if board.is_king_in_check(color):
                return -99999 + (self.max_depth - depth), None  # 被将死
            else:
                return -99998 + (self.max_depth - depth), None  # 被困毙

        # 置换表查找
        hash_key = self.tt.compute_hash(board)
        tt_score, tt_move = self.tt.probe(hash_key, depth, alpha, beta)
        if tt_score is not None:
            return tt_score, tt_move

        # 走法排序
        ordered_moves = _order_moves(board, moves, tt_move)

        best_move = ordered_moves[0] if ordered_moves else None
        flag = TranspositionTable.UPPER_BOUND  # type: ignore

        if is_maximizing:
            value = -999999
            for move in ordered_moves:
                saved = self._make_move(board, move)
                child_val, _ = self._alpha_beta(
                    board, depth - 1, alpha, beta, False
                )
                self._unmake_move(board, move, saved)

                if child_val > value:
                    value = child_val
                    best_move = move
                    if value > alpha:
                        alpha = value
                        flag = TranspositionTable.EXACT  # type: ignore
                    if alpha >= beta:
                        flag = TranspositionTable.LOWER_BOUND  # type: ignore
                        # 存储杀手走法
                        self.killer_moves[depth][1] = self.killer_moves[depth][0]
                        self.killer_moves[depth][0] = move
                        break
            # 存置换表
            self.tt.store(hash_key, depth, value, flag, best_move)
            return value, best_move
        else:
            value = 999999
            for move in ordered_moves:
                saved = self._make_move(board, move)
                child_val, _ = self._alpha_beta(
                    board, depth - 1, alpha, beta, True
                )
                self._unmake_move(board, move, saved)

                if child_val < value:
                    value = child_val
                    best_move = move
                    if value < beta:
                        beta = value
                        flag = TranspositionTable.EXACT  # type: ignore
                    if alpha >= beta:
                        flag = TranspositionTable.UPPER_BOUND  # type: ignore
                        self.killer_moves[depth][1] = self.killer_moves[depth][0]
                        self.killer_moves[depth][0] = move
                        break
            self.tt.store(hash_key, depth, value, flag, best_move)
            return value, best_move

    def _make_move(self, board, move):
        """执行走法并切换走棋方，返回 (captured, moved) 用于撤销"""
        (fr, fc), (tr, tc) = move
        captured = board.get_piece(tr, tc)
        moved = board.get_piece(fr, fc)
        board.set_piece(tr, tc, moved)
        board.set_piece(fr, fc, None)
        board.current_player = BLACK if board.current_player == RED else RED
        return (captured, moved)

    def _unmake_move(self, board, move, saved):
        """撤销走法"""
        (fr, fc), (tr, tc) = move
        captured, moved = saved
        board.set_piece(fr, fc, moved)
        board.set_piece(tr, tc, captured)
        board.current_player = BLACK if board.current_player == RED else RED

    def get_recommendation(self, board):
        """
        获取 AI 推荐走法（不改变局面状态）
        返回推荐的走法列表 [{from, to, score, description}, ...]
        """
        color = board.current_player
        moves = get_all_legal_moves(board, color)

        if not moves:
            return []

        # 对每个合法走法进行浅层搜索评估
        recommendations = []
        for move in moves:
            saved = self._make_move(board, move)
            # 浅搜索评估
            score = evaluate_board(board)
            self._unmake_move(board, move, saved)

            (fr, fc), (tr, tc) = move
            recommendations.append({
                'from': f'{chr(ord("a") + fc)}{fr}',
                'to': f'{chr(ord("a") + tc)}{tr}',
                'from_row': fr,
                'from_col': fc,
                'to_row': tr,
                'to_col': tc,
                'score': round(score, 1),
            })

        # 按分数排序（红方高分在前，黑方低分在前）
        if color == RED:
            recommendations.sort(key=lambda x: x['score'], reverse=True)
        else:
            recommendations.sort(key=lambda x: x['score'])

        return recommendations[:5]  # 返回前5个推荐

    def get_stats(self):
        """获取搜索统计信息"""
        elapsed = time.time() - self.start_time
        nps = self.nodes_searched / max(elapsed, 0.001)
        return {
            'nodes': self.nodes_searched,
            'time': round(elapsed, 3),
            'nps': int(nps),
            'depth': self.max_depth,
        }
