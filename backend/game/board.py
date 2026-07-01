"""
棋盘表示与状态管理
"""
import copy
from .constants import (
    ROWS, COLS, RED, BLACK, KING,
    INITIAL_FEN, FEN_TO_PIECE, FEN_PIECES_RED, FEN_PIECES_BLACK,
)


class Board:
    """中国象棋棋盘"""

    def __init__(self, fen=None):
        """从 FEN 字符串初始化棋盘"""
        self.board = [[None for _ in range(COLS)] for _ in range(ROWS)]
        self.current_player = RED
        if fen is None:
            fen = INITIAL_FEN
        self.load_fen(fen)

    def load_fen(self, fen):
        """从 FEN 字符串加载局面"""
        parts = fen.strip().split()
        if len(parts) < 2:
            raise ValueError(f"Invalid FEN: {fen}")

        board_str = parts[0]
        rows = board_str.split('/')
        if len(rows) != ROWS:
            raise ValueError(f"FEN has {len(rows)} rows, expected {ROWS}")

        for r, row_str in enumerate(rows):
            c = 0
            for ch in row_str:
                if ch.isdigit():
                    skip = int(ch)
                    for _ in range(skip):
                        self.board[r][c] = None
                        c += 1
                else:
                    if ch in FEN_TO_PIECE:
                        self.board[r][c] = FEN_TO_PIECE[ch]
                    c += 1

        self.current_player = RED if parts[1] == 'w' else BLACK

    def to_fen(self):
        """将当前局面转换为 FEN 字符串"""
        fen_rows = []
        for r in range(ROWS):
            row_str = ''
            empty = 0
            for c in range(COLS):
                piece = self.board[r][c]
                if piece is None:
                    empty += 1
                else:
                    if empty > 0:
                        row_str += str(empty)
                        empty = 0
                    color, ptype = piece
                    if color == RED:
                        row_str += FEN_PIECES_RED[ptype]
                    else:
                        row_str += FEN_PIECES_BLACK[ptype]
            if empty > 0:
                row_str += str(empty)
            fen_rows.append(row_str)

        fen = '/'.join(fen_rows)
        fen += ' w' if self.current_player == RED else ' b'
        return fen

    def get_piece(self, row, col):
        """获取指定位置的棋子，返回 (color, piece_type) 或 None"""
        if 0 <= row < ROWS and 0 <= col < COLS:
            return self.board[row][col]
        return None

    def set_piece(self, row, col, piece):
        """设置指定位置的棋子"""
        self.board[row][col] = piece

    def find_king(self, color):
        """找到指定颜色帅/将的位置"""
        for r in range(ROWS):
            for c in range(COLS):
                piece = self.board[r][c]
                if piece and piece[0] == color and piece[1] == KING:
                    return (r, c)
        return None

    def is_king_in_check(self, color):
        """判断指定颜色的帅/将是否被将军"""
        from .pieces import get_pseudo_legal_moves
        king_pos = self.find_king(color)
        if king_pos is None:
            return True  # 将被吃了

        opponent = BLACK if color == RED else RED
        # 检查对方所有棋子是否能攻击到帅/将
        for r in range(ROWS):
            for c in range(COLS):
                piece = self.board[r][c]
                if piece and piece[0] == opponent:
                    moves = get_pseudo_legal_moves(self.board, r, c)
                    if king_pos in moves:
                        return True

        # 检查飞将规则
        if self._kings_facing():
            return True

        return False

    def _kings_facing(self):
        """检查两个帅/将是否对面（飞将）"""
        red_king = self.find_king(RED)
        black_king = self.find_king(BLACK)
        if red_king is None or black_king is None:
            return False

        # 必须在同一列
        if red_king[1] != black_king[1]:
            return False

        # 检查中间是否有棋子
        col = red_king[1]
        min_row = min(red_king[0], black_king[0])
        max_row = max(red_king[0], black_king[0])
        for r in range(min_row + 1, max_row):
            if self.board[r][col] is not None:
                return False
        return True

    def make_move(self, from_pos, to_pos):
        """
        执行走法，返回 (成功, 被吃的棋子, 移动的棋子)
        不检查合法性，仅执行移动
        """
        fr, fc = from_pos
        tr, tc = to_pos
        moving_piece = self.board[fr][fc]
        captured_piece = self.board[tr][tc]
        self.board[tr][tc] = moving_piece
        self.board[fr][fc] = None
        return True, captured_piece, moving_piece

    def unmake_move(self, from_pos, to_pos, captured_piece, moving_piece):
        """撤销走法"""
        fr, fc = from_pos
        tr, tc = to_pos
        self.board[fr][fc] = moving_piece
        self.board[tr][tc] = captured_piece

    def copy(self):
        """深拷贝棋盘"""
        new_board = Board()
        new_board.board = copy.deepcopy(self.board)
        new_board.current_player = self.current_player
        return new_board

    def get_all_pieces(self, color):
        """获取指定颜色的所有棋子位置"""
        pieces = []
        for r in range(ROWS):
            for c in range(COLS):
                piece = self.board[r][c]
                if piece and piece[0] == color:
                    pieces.append((r, c, piece[1]))
        return pieces

    def clone_board_array(self):
        """返回棋盘数组的深拷贝"""
        return copy.deepcopy(self.board)
