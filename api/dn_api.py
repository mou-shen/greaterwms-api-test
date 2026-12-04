"""出库 DN 模块接口封装。"""


class DnApi:
    def __init__(self, client):
        self.client = client

    def create_order(self, customer, creater="tester"):
        """建出库单。dn_code / bar_code 由后端自动生成。"""
        return self.client.request(
            "POST", "/dn/list/",
            json={"customer": customer, "creater": creater}).json()

    def add_detail(self, dn_code, customer, goods_codes, qtys):
        """加出库明细。goods_code / goods_qty 传数组。"""
        return self.client.request(
            "POST", "/dn/detail/",
            json={"dn_code": dn_code, "customer": customer,
                  "goods_code": goods_codes, "goods_qty": qtys}).json()

    def new_order(self, pk):
        """订单释放(确认订单)：状态 1 -> 2"""
        return self.client.request("POST", f"/dn/neworder/{pk}/").json()

    def order_release(self):
        """生成拣货单：状态 2 -> 3（批量处理所有待释放订单）"""
        return self.client.request("POST", "/dn/orderrelease/").json()

    def get_picking_list(self, pk):
        """取拣货单（返回列表，含 t_code / pick_qty）。pk = 出库单 id。"""
        return self.client.request("GET", f"/dn/pickinglist/{pk}/").json()

    def picked(self, pk, dn_code, customer, goods_data):
        """拣货：状态 3 -> 4（onhand_stock 在这里扣减）
        goods_data: [{"goods_code": "A00001", "t_code": "...", "pick_qty": 10}]
        """
        return self.client.request(
            "POST", f"/dn/picked/{pk}/",
            json={"dn_code": dn_code, "customer": customer,
                  "goodsData": goods_data}).json()

    def dispatch(self, pk, dn_code, driver):
        """发货：状态 4 -> 5"""
        return self.client.request(
            "POST", f"/dn/dispatch/{pk}/",
            json={"dn_code": dn_code, "driver": driver}).json()

    def pod(self, pk, dn_code, goods_data):
        """回单(POD)：状态 5 -> 6
        goods_data: [{"goods_code": "A00001", "intransit_qty": 10, "delivery_damage_qty": 0}]
        """
        return self.client.request(
            "POST", f"/dn/pod/{pk}/",
            json={"dn_code": dn_code, "goodsData": goods_data}).json()
    def get_detail(self, dn_code, goods_code=None):
        """查出库明细（按 dn_code 过滤，可选 goods_code）。"""
        body = self.client.request("GET", f"/dn/detail/?dn_code={dn_code}").json()
        for row in body.get("results", []):
            if goods_code is None or row.get("goods_code") == goods_code:
                return row
        return None
