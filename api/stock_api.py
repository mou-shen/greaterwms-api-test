"""库存模块接口封装。"""


class StockApi:
    def __init__(self, client):
        self.client = client

    def list_stock(self):
        return self.client.request("GET", "/stock/list/").json()

    def get_goods_stock(self, goods_code):
        """按商品编码取库存行，没有则返回 None。"""
        body = self.list_stock()
        for row in body.get("results", []):
            if row.get("goods_code") == goods_code:
                return row
        return None
