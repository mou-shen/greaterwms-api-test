"""测试夹具：只负责'组装'对象，不写业务。

数据清理：_regression_cleanup 会话级 autouse 夹具 ——
跑之前快照会被改动的小表 + 记录累积表最大 id，跑完恢复，
保证每次回归数据库都回到初始状态，可无限次重复。
"""
import sqlite3

import pytest

from config import config
from common.http_client import HttpClient
from api.login_api import LoginApi
from api.asn_api import AsnApi
from api.dn_api import DnApi
from api.stock_api import StockApi

DB_PATH = config.DB_PATH

# 会被入库/出库改动"现有行"的小表 → 快照后整体恢复
SNAPSHOT_TABLES = ["stocklist", "stockbin", "binset", "cyclecountday", "warehouse", "company", "staff",
                     "goods", "goodsunit", "goodsclass", "goodscolor", "goodsbrand", "goodsshape", "goodsspecs", "goodsorigin"]
# 测试只往里"新增行"的表 → 按 id 删除新增部分
APPEND_TABLES = ["asnlist", "asndetail", "dnlist", "dndetail", "pickinglist",
                 "scanner", "qtyrecorder", "throttle", "dispatchlist",
                 "transportationfee", "manualcyclecount",
                 "supplier", "customer",
                 "binsize", "binproperty",
                 "driver", "capital", "auth_user", "user_profile"]


@pytest.fixture(scope="session", autouse=True)
def _regression_cleanup():
    """回归数据清理：快照 -> 跑 -> 恢复。"""
    conn = sqlite3.connect(DB_PATH, timeout=20)
    cur = conn.cursor()

    snapshots = {}
    for t in SNAPSHOT_TABLES:
        try:
            cur.execute(f"SELECT * FROM {t}")
            snapshots[t] = ([d[0] for d in cur.description], cur.fetchall())
        except Exception:
            snapshots[t] = None

    max_ids = {}
    for t in APPEND_TABLES:
        try:
            cur.execute(f"SELECT MAX(id) FROM {t}")
            r = cur.fetchone()[0]
            max_ids[t] = r if r is not None else 0
        except Exception:
            max_ids[t] = 0
    conn.close()

    yield

    conn = sqlite3.connect(DB_PATH, timeout=20)
    cur = conn.cursor()
    for t, data in snapshots.items():
        if data is None:
            continue
        cols, rows = data
        cur.execute(f"DELETE FROM {t}")
        for r in rows:
            ph = ",".join("?" * len(cols))
            cur.execute(f"INSERT INTO {t} ({','.join(cols)}) VALUES ({ph})", r)
    for t, mid in max_ids.items():
        cur.execute(f"DELETE FROM {t} WHERE id > ?", (mid,))
    conn.commit()
    conn.close()


@pytest.fixture(scope="session")
def client():
    tmp = HttpClient(config.BASE_URL, timeout=config.TIMEOUT)
    token = LoginApi(tmp).get_token(config.USERNAME, config.PASSWORD)
    return HttpClient(config.BASE_URL, token=token, operator=config.OPERATOR,
                      timeout=config.TIMEOUT)


@pytest.fixture
def api(client):
    def _call(method, path, **kwargs):
        resp = client.request(method, path, **kwargs)
        assert resp.status_code == 200, f"HTTP {resp.status_code}: {resp.text}"
        return resp.json()
    return _call


@pytest.fixture
def asn_api(client):
    return AsnApi(client)


@pytest.fixture
def dn_api(client):
    return DnApi(client)


@pytest.fixture
def stock_api(client):
    return StockApi(client)
