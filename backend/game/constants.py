"""
中国象棋常量定义
"""

# 棋盘尺寸
ROWS = 10
COLS = 9

# 颜色
RED = 0
BLACK = 1

# 棋子类型
KING = 0      # 帅/将
ADVISOR = 1   # 仕/士
ELEPHANT = 2  # 相/象
HORSE = 3     # 馬/马
ROOK = 4      # 車/车
CANNON = 5    # 炮
PAWN = 6      # 兵/卒

# 棋子中文名称
PIECE_NAMES = {
    RED: {KING: '帅', ADVISOR: '仕', ELEPHANT: '相', HORSE: '馬', ROOK: '車', CANNON: '炮', PAWN: '兵'},
    BLACK: {KING: '将', ADVISOR: '士', ELEPHANT: '象', HORSE: '马', ROOK: '车', CANNON: '炮', PAWN: '卒'},
}

# FEN 字符映射
FEN_PIECES_RED = {KING: 'K', ADVISOR: 'A', ELEPHANT: 'B', HORSE: 'N', ROOK: 'R', CANNON: 'C', PAWN: 'P'}
FEN_PIECES_BLACK = {KING: 'k', ADVISOR: 'a', ELEPHANT: 'b', HORSE: 'n', ROOK: 'r', CANNON: 'c', PAWN: 'p'}
FEN_TO_PIECE = {
    'K': (RED, KING), 'A': (RED, ADVISOR), 'B': (RED, ELEPHANT),
    'N': (RED, HORSE), 'R': (RED, ROOK), 'C': (RED, CANNON), 'P': (RED, PAWN),
    'k': (BLACK, KING), 'a': (BLACK, ADVISOR), 'b': (BLACK, ELEPHANT),
    'n': (BLACK, HORSE), 'r': (BLACK, ROOK), 'c': (BLACK, CANNON), 'p': (BLACK, PAWN),
}

# 棋子基础价值
PIECE_VALUES = {
    KING: 10000,
    ADVISOR: 20,
    ELEPHANT: 20,
    HORSE: 40,
    ROOK: 90,
    CANNON: 45,
    PAWN: 10,
}

# 初始棋盘 FEN
INITIAL_FEN = "rnbakabnr/9/1c5c1/p1p1p1p1p/9/9/P1P1P1P1P/1C5C1/9/RNBAKABNR w"

# 方向向量
DIRECTIONS = {
    'orthogonal': [(0, 1), (0, -1), (1, 0), (-1, 0)],
    'diagonal': [(1, 1), (1, -1), (-1, 1), (-1, -1)],
}
