# ============ 测试环境配置 ============
# 换环境 / 换账号，只改这一个文件，或用环境变量覆盖
import os
from pathlib import Path

# 被测系统地址（环境变量 WMS_BASE_URL 可覆盖）
BASE_URL = os.environ.get("WMS_BASE_URL", "http://127.0.0.1:8008")

# 被测系统(GreaterWMS)的 sqlite3 数据库路径，数据清理用。
# 优先读环境变量 WMS_DB_PATH；默认假设 GreaterWMS 与本项目是同级目录。
DB_PATH = os.environ.get(
    "WMS_DB_PATH",
    str(Path(__file__).resolve().parent.parent.parent / "GreaterWMS-master" / "db.sqlite3"),
)

# 业务登录账号
USERNAME = "tester"
PASSWORD = "Aa123456"

# 写接口需要的 Operator 头：staff 表里 tester 的 id（=1）
OPERATOR = "1"

# 请求超时（秒）
TIMEOUT = 15

# ---- 主流程用的种子数据（库中已存在，都属于 tester）----
DEFAULT_SUPPLIER = "Supplier Name-1"
DEFAULT_GOODS_CODE = "A00001"
DEFAULT_BIN = "A010101"
DEFAULT_CUSTOMER = "Customer Name-1"
DEFAULT_DRIVER = "Driver Name-1"
