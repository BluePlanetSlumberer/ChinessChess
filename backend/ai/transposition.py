"""
置换表 - 使用 Zobrist 哈希缓存搜索过的局面
"""
import random


class TranspositionTable:
    """置换表，用于存储已搜索过的局面评分"""

    # 条目类型
    EXACT = 0       # 精确值
    LOWER_BOUND = 1  # Beta 截断下界
    UPPER_BOUND = 2  # Alpha 截断上界

    def __init__(self, size_mb=32):
        """初始化置换表，默认 32MB"""
        # 计算可存储的条目数
        entry_size = 32  # 每条目约 32 字节
        self.max_entries = (size_mb * 1024 * 1024) // entry_size
        self.table = {}
        self.zobrist_keys = self._init_zobrist()

    def _init_zobrist(self):
        """初始化 Zobrist 随机数表"""
        random.seed(42)  # 固定种子以保持一致性
        keys = {}
        # 为每个 (row, col, color, piece_type) 生成随机数
        for r in range(10):
            for c in range(9):
                for color in range(2):
                    for ptype in range(7):
                        keys[(r, c, color, ptype)] = random.getrandbits(64)
        # 当前走棋方
        keys['side'] = random.getrandbits(64)
        return keys

    def compute_hash(self, board):
        """计算局面 Zobrist 哈希值"""
        h = 0
        for r in range(10):
            for c in range(9):
                piece = board.board[r][c]
                if piece is not None:
                    color, ptype = piece
                    h ^= self.zobrist_keys[(r, c, color, ptype)]
        if board.current_player == 1:  # BLACK
            h ^= self.zobrist_keys['side']
        return h

    def store(self, hash_key, depth, score, flag, best_move=None):
        """存储局面评分"""
        if len(self.table) >= self.max_entries:
            # 简单清理策略：删除一半
            keys_to_delete = list(self.table.keys())[:len(self.table) // 4]
            for k in keys_to_delete:
                del self.table[k]

        self.table[hash_key] = {
            'depth': depth,
            'score': score,
            'flag': flag,
            'best_move': best_move,
        }

    def probe(self, hash_key, depth, alpha, beta):
        """查找置换表"""
        entry = self.table.get(hash_key)
        if entry is None:
            return None, None

        if entry['depth'] >= depth:
            score = entry['score']
            if entry['flag'] == self.EXACT:
                return score, entry.get('best_move')
            elif entry['flag'] == self.LOWER_BOUND and score >= beta:
                return score, entry.get('best_move')
            elif entry['flag'] == self.UPPER_BOUND and score <= alpha:
                return score, entry.get('best_move')

        return None, entry.get('best_move')

    def clear(self):
        """清空置换表"""
        self.table.clear()

    def size(self):
        """返回当前条目数"""
        return len(self.table)
