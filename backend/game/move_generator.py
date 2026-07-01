"""
合法走法生成器 - 生成所有合法走法，包括将军检测
"""
from .constants import ROWS, COLS, RED, BLACK
from .pieces import get_pseudo_legal_moves


def get_legal_moves(board, row, col):
    """
    获取指定位置棋子的所有合法走法
    合法走法 = 伪合法走法 - 走后导致己方被将的走法
    """
    piece = board.get_piece(row, col)
    if piece is None:
        return []

    color = piece[0]
    pseudo_moves = get_pseudo_legal_moves(board.board, row, col)
    legal_moves = []

    for move in pseudo_moves:
        # 模拟走子
        captured = board.get_piece(move[0], move[1])
        board.set_piece(move[0], move[1], piece)
        board.set_piece(row, col, None)

        # 检查走后己方是否被将
        if not board.is_king_in_check(color):
            # 额外检查飞将规则
            if not board._kings_facing():
                legal_moves.append(move)

        # 撤销走子
        board.set_piece(row, col, piece)
        board.set_piece(move[0], move[1], captured)

    return legal_moves


def get_all_legal_moves(board, color):
    """获取指定颜色的所有合法走法，返回 [(from_pos, to_pos), ...]"""
    all_moves = []
    for r in range(ROWS):
        for c in range(COLS):
            piece = board.get_piece(r, c)
            if piece and piece[0] == color:
                moves = get_legal_moves(board, r, c)
                for move in moves:
                    all_moves.append(((r, c), move))
    return all_moves


def is_checkmate(board, color):
    """判断指定颜色是否被将死（无合法走法且被将军）"""
    if not board.is_king_in_check(color):
        return False
    return len(get_all_legal_moves(board, color)) == 0


def is_stalemate(board, color):
    """判断指定颜色是否被困毙（无合法走法但未被将军）"""
    if board.is_king_in_check(color):
        return False
    return len(get_all_legal_moves(board, color)) == 0


def is_game_over(board):
    """
    判断游戏是否结束
    返回 (True, message) 或 (False, None)
    """
    color = board.current_player
    if is_checkmate(board, color):
        winner = '红方' if color == BLACK else '黑方'
        return True, f'将死！{winner}获胜！'
    if is_stalemate(board, color):
        winner = '红方' if color == BLACK else '黑方'
        return True, f'困毙！{winner}获胜！'
    return False, None


def is_move_legal(board, from_pos, to_pos):
    """检查走法是否合法"""
    fr, fc = from_pos
    legal_moves = get_legal_moves(board, fr, fc)
    return to_pos in legal_moves


def pos_to_algebraic(pos):
    """将 (row, col) 转换为代数表示，如 (9, 4) -> 'e0'"""
    row, col = pos
    # col: 0=a, 1=b, ..., 8=i
    file_char = chr(ord('a') + col)
    return f"{file_char}{row}"


def algebraic_to_pos(alg):
    """将代数表示转换为 (row, col)，如 'e0' -> (9, 4)"""
    file_char = alg[0]
    row = int(alg[1:])
    col = ord(file_char) - ord('a')
    return (row, col)
