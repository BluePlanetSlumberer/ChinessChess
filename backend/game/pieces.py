"""
棋子走法规则 - 生成每种棋子的伪合法走法（不考虑将军后自家被将）
"""
from .constants import (
    ROWS, COLS, RED, BLACK,
    KING, ADVISOR, ELEPHANT, HORSE, ROOK, CANNON, PAWN,
    DIRECTIONS,
)


def is_in_board(row, col):
    """判断坐标是否在棋盘内"""
    return 0 <= row < ROWS and 0 <= col < COLS


def is_in_palace(row, col, color):
    """判断坐标是否在九宫格内"""
    if color == BLACK:
        return 0 <= row <= 2 and 3 <= col <= 5
    else:
        return 7 <= row <= 9 and 3 <= col <= 5


def is_own_side(row, color):
    """判断行是否在己方半场（用于象/相、兵/卒等）"""
    if color == BLACK:
        return row <= 4
    else:
        return row >= 5


def get_king_moves(board, row, col, color):
    """帅/将的走法：九宫内一步直行，不能与对方将帅对面"""
    moves = []
    for dr, dc in DIRECTIONS['orthogonal']:
        nr, nc = row + dr, col + dc
        if is_in_palace(nr, nc, color):
            target = board[nr][nc]
            if target is None or target[0] != color:
                moves.append((nr, nc))
    # 飞将规则在 move_generator 中统一处理
    return moves


def get_advisor_moves(board, row, col, color):
    """仕/士的走法：九宫内一步斜行"""
    moves = []
    for dr, dc in DIRECTIONS['diagonal']:
        nr, nc = row + dr, col + dc
        if is_in_palace(nr, nc, color):
            target = board[nr][nc]
            if target is None or target[0] != color:
                moves.append((nr, nc))
    return moves


def get_elephant_moves(board, row, col, color):
    """相/象的走法：田字对角，不能过河，注意塞眼"""
    moves = []
    # 四个对角线方向（两步）
    eye_positions = [
        (row - 1, col - 1, row - 2, col - 2),  # 左上
        (row - 1, col + 1, row - 2, col + 2),  # 右上
        (row + 1, col - 1, row + 2, col - 2),  # 左下
        (row + 1, col + 1, row + 2, col + 2),  # 右下
    ]
    for eye_r, eye_c, target_r, target_c in eye_positions:
        if not is_in_board(target_r, target_c):
            continue
        if not is_own_side(target_r, color):
            continue
        # 检查象眼（塞眼）
        if board[eye_r][eye_c] is not None:
            continue
        target = board[target_r][target_c]
        if target is None or target[0] != color:
            moves.append((target_r, target_c))
    return moves


def get_horse_moves(board, row, col, color):
    """馬/马的走法：日字走法，注意蹩脚"""
    moves = []
    # 马脚位置和对应的目标位置
    horse_moves = [
        (-1, 0, -2, -1),  # 上 -> 左上
        (-1, 0, -2, 1),   # 上 -> 右上
        (1, 0, 2, -1),    # 下 -> 左下
        (1, 0, 2, 1),     # 下 -> 右下
        (0, -1, -1, -2),  # 左 -> 左上
        (0, -1, 1, -2),   # 左 -> 左下
        (0, 1, -1, 2),    # 右 -> 右上
        (0, 1, 1, 2),     # 右 -> 右下
    ]
    for leg_r, leg_c, target_r, target_c in horse_moves:
        leg_r, leg_c = row + leg_r, col + leg_c
        target_r, target_c = row + target_r, col + target_c
        if not is_in_board(target_r, target_c):
            continue
        # 检查蹩脚
        if board[leg_r][leg_c] is not None:
            continue
        target = board[target_r][target_c]
        if target is None or target[0] != color:
            moves.append((target_r, target_c))
    return moves


def get_rook_moves(board, row, col, color):
    """車/车的走法：直线走，无子可挡"""
    moves = []
    for dr, dc in DIRECTIONS['orthogonal']:
        nr, nc = row + dr, col + dc
        while is_in_board(nr, nc):
            target = board[nr][nc]
            if target is None:
                moves.append((nr, nc))
            else:
                if target[0] != color:
                    moves.append((nr, nc))
                break
            nr, nc = nr + dr, nc + dc
    return moves


def get_cannon_moves(board, row, col, color):
    """炮的走法：直线走不吃子时不能跳，吃子时必须翻过一座炮架"""
    moves = []
    for dr, dc in DIRECTIONS['orthogonal']:
        nr, nc = row + dr, col + dc
        # 不吃子的走法 - 直线走到第一个棋子前
        while is_in_board(nr, nc):
            target = board[nr][nc]
            if target is None:
                moves.append((nr, nc))
            else:
                # 找到炮架，准备翻山吃子
                nr, nc = nr + dr, nc + dc
                while is_in_board(nr, nc):
                    target2 = board[nr][nc]
                    if target2 is not None:
                        if target2[0] != color:
                            moves.append((nr, nc))
                        break
                    nr, nc = nr + dr, nc + dc
                break
            nr, nc = nr + dr, nc + dc
    return moves


def get_pawn_moves(board, row, col, color):
    """兵/卒的走法：未过河只能前进，过河可左右和前，不能后退"""
    moves = []
    if color == RED:
        forward = -1  # 红方向上（行减少）
    else:
        forward = 1   # 黑方向下（行增加）

    # 前进
    nr, nc = row + forward, col
    if is_in_board(nr, nc):
        target = board[nr][nc]
        if target is None or target[0] != color:
            moves.append((nr, nc))

    # 如果过河了，可以左右走
    if not is_own_side(row, color):
        for dc in (-1, 1):
            nr, nc = row, col + dc
            if is_in_board(nr, nc):
                target = board[nr][nc]
                if target is None or target[0] != color:
                    moves.append((nr, nc))

    return moves


# 棋子类型 -> 走法生成函数映射
MOVE_GENERATORS = {
    KING: get_king_moves,
    ADVISOR: get_advisor_moves,
    ELEPHANT: get_elephant_moves,
    HORSE: get_horse_moves,
    ROOK: get_rook_moves,
    CANNON: get_cannon_moves,
    PAWN: get_pawn_moves,
}


def get_pseudo_legal_moves(board, row, col):
    """获取指定位置的棋子的伪合法走法"""
    piece = board[row][col]
    if piece is None:
        return []
    color, piece_type = piece
    generator = MOVE_GENERATORS.get(piece_type)
    if generator:
        return generator(board, row, col, color)
    return []
