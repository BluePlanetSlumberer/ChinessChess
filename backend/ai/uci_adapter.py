"""
UCI 引擎适配器 - 用于与 Pikafish 等 UCI 中国象棋引擎通信
"""
import subprocess
import threading
import queue
import time
import os
import logging

logger = logging.getLogger(__name__)


class UCIEngine:
    """UCI 协议引擎适配器，用于对接 Pikafish 等外部引擎"""

    def __init__(self, engine_path=None, nnue_path=None):
        """
        初始化 UCI 引擎
        :param engine_path: Pikafish 可执行文件路径
        :param nnue_path: NNUE 权重文件路径
        """
        self.engine_path = engine_path
        self.nnue_path = nnue_path
        self.process = None
        self.response_queue = queue.Queue()
        self.lock = threading.Lock()
        self.initialized = False
        self.available = False

        if engine_path and os.path.exists(engine_path):
            try:
                self._start_engine()
            except Exception as e:
                logger.warning(f"Failed to start UCI engine: {e}")
                self.available = False
        else:
            logger.info("No UCI engine path provided, using built-in AI")
            self.available = False

    def _start_engine(self):
        """启动引擎进程"""
        try:
            self.process = subprocess.Popen(
                [self.engine_path],
                stdin=subprocess.PIPE,
                stdout=subprocess.PIPE,
                stderr=subprocess.PIPE,
                text=True,
                bufsize=1,
            )

            # 启动输出读取线程
            self.reader_thread = threading.Thread(
                target=self._read_output, daemon=True
            )
            self.reader_thread.start()

            # 初始化 UCI 协议
            self._send_command("uci")
            response = self._wait_for("uciok", timeout=5.0)
            if response is None:
                raise RuntimeError("Engine did not respond to uci command")

            # 设置 NNUE 权重路径（如果提供）
            if self.nnue_path and os.path.exists(self.nnue_path):
                self._send_command(f"setoption name EvalFile value {self.nnue_path}")

            self._send_command("isready")
            response = self._wait_for("readyok", timeout=5.0)
            if response is None:
                raise RuntimeError("Engine did not respond to isready command")

            self.initialized = True
            self.available = True
            logger.info("UCI engine initialized successfully")

        except Exception as e:
            logger.error(f"Failed to initialize UCI engine: {e}")
            self.available = False
            self._stop_engine()

    def _send_command(self, cmd):
        """向引擎发送命令"""
        if self.process and self.process.stdin:
            try:
                self.process.stdin.write(cmd + "\n")
                self.process.stdin.flush()
            except Exception as e:
                logger.error(f"Failed to send command '{cmd}': {e}")

    def _read_output(self):
        """持续读取引擎输出"""
        try:
            while self.process and self.process.stdout:
                line = self.process.stdout.readline()
                if not line:
                    break
                line = line.strip()
                if line:
                    self.response_queue.put(line)
        except Exception:
            pass

    def _wait_for(self, keyword, timeout=5.0):
        """等待引擎输出包含指定关键词的行"""
        start = time.time()
        while time.time() - start < timeout:
            try:
                line = self.response_queue.get(timeout=0.1)
                if keyword in line:
                    return line
            except queue.Empty:
                continue
        return None

    def _uci_to_fen_coords(self, uci_alg):
        """
        将 Pikafish UCI 坐标转换为标准 FEN 坐标
        Pikafish: row 0 = RED 方底部 (红方底线)
        标准 FEN: row 0 = 棋盘顶部 (黑方底线)
        转换公式: fen_row = 9 - uci_row
        """
        col = ord(uci_alg[0]) - ord('a')
        row = 9 - int(uci_alg[1])
        return (row, col)

    def get_best_move(self, fen, movetime=2000, depth=None):
        """
        获取引擎推荐的最佳走法
        :param fen: 当前局面 FEN 字符串 (标准格式, row 0 = 黑方顶部)
        :param movetime: 思考时间（毫秒）
        :param depth: 搜索深度（如果指定则优先使用）
        :return: ((from_row, from_col), (to_row, to_col)) 或 None (FEN坐标)
        """
        if not self.available:
            return None

        with self.lock:
            try:
                # 清空响应队列
                while not self.response_queue.empty():
                    self.response_queue.get_nowait()

                # 发送局面 (FEN 格式与 Pikafish 兼容，无需转换)
                self._send_command(f"position fen {fen}")

                # 开始搜索
                if depth:
                    self._send_command(f"go depth {depth}")
                else:
                    self._send_command(f"go movetime {movetime}")

                # 等待最佳走法
                start = time.time()
                timeout_sec = max(movetime / 1000 + 2, 5)
                while time.time() - start < timeout_sec:
                    line = self._wait_for("bestmove", timeout=0.1)
                    if line:
                        # 解析 bestmove
                        parts = line.split()
                        if len(parts) >= 2:
                            bestmove = parts[1]
                            if len(bestmove) >= 4:
                                # UCI 格式: 例如 "b2e2" (from + to)
                                # 需要从 Pikafish 坐标转换为标准 FEN 坐标
                                from_pos = self._uci_to_fen_coords(bestmove[:2])
                                to_pos = self._uci_to_fen_coords(bestmove[2:4])
                                return (from_pos, to_pos)
                        return None

                return None

            except Exception as e:
                logger.error(f"Error getting best move: {e}")
                return None

    def get_analysis(self, fen, movetime=1000):
        """
        获取局面分析（用于推荐功能）
        :return: 走法列表 (FEN坐标)，按评分排序
        """
        if not self.available:
            return []

        with self.lock:
            try:
                while not self.response_queue.empty():
                    self.response_queue.get_nowait()

                self._send_command(f"position fen {fen}")
                # 使用 MultiPV 获取多个推荐走法
                self._send_command("setoption name MultiPV value 5")
                self._send_command(f"go movetime {movetime}")
                self._send_command("setoption name MultiPV value 1")

                # 收集分析信息
                analysis = []
                start = time.time()
                timeout_sec = max(movetime / 1000 + 2, 3)

                while time.time() - start < timeout_sec:
                    try:
                        line = self.response_queue.get(timeout=0.1)
                        if "bestmove" in line:
                            break
                        # 解析 info 行中的走法评分
                        if line.startswith("info") and "pv" in line:
                            parts = line.split()
                            score = None
                            pv_moves = []

                            for i, p in enumerate(parts):
                                if p == "score" and i + 2 < len(parts):
                                    if parts[i + 1] == "cp":
                                        score = int(parts[i + 2])
                                    elif parts[i + 1] == "mate":
                                        score = 9999 if int(parts[i + 2]) > 0 else -9999
                                if p == "pv":
                                    pv_moves = parts[i + 1:]
                                    break

                            if pv_moves:
                                first_move = pv_moves[0]
                                if len(first_move) >= 4:
                                    from_pos = self._uci_to_fen_coords(first_move[:2])
                                    to_pos = self._uci_to_fen_coords(first_move[2:4])
                                    analysis.append({
                                        'from_row': from_pos[0],
                                        'from_col': from_pos[1],
                                        'to_row': to_pos[0],
                                        'to_col': to_pos[1],
                                        'score': score if score is not None else 0,
                                    })
                    except queue.Empty:
                        continue

                return analysis[:5]

            except Exception as e:
                logger.error(f"Error getting analysis: {e}")
                return []

    def _stop_engine(self):
        """停止引擎"""
        if self.process:
            try:
                self._send_command("quit")
                self.process.wait(timeout=2)
            except Exception:
                try:
                    self.process.kill()
                except Exception:
                    pass
            self.process = None
            self.available = False
            self.initialized = False

    def stop(self):
        """停止引擎（公开接口）"""
        self._stop_engine()

    def is_available(self):
        """检查引擎是否可用"""
        return self.available

    def __del__(self):
        self._stop_engine()
