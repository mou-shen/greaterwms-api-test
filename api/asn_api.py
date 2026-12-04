"""入库 ASN 模块接口封装。用例层只调这里的方法，不碰 URL 和字段。"""


class AsnApi:
    def __init__(self, client):
        self.client = client

    def create_order(self, supplier, creater="tester"):
        """建入库单。asn_code / bar_code 由后端自动生成。"""
        return self.client.request(
            "POST", "/asn/list/",
            json={"supplier": supplier, "creater": creater}).json()

    def add_detail(self, asn_code, supplier, goods_codes, qtys):
        """加入库明细。goods_code / goods_qty 传数组（支持多商品）。"""
        return self.client.request(
            "POST", "/asn/detail/",
            json={"asn_code": asn_code, "supplier": supplier,
                  "goods_code": goods_codes, "goods_qty": qtys}).json()

    def preload(self, pk):
        """预到货：状态 1 -> 2"""
        return self.client.request("POST", f"/asn/preload/{pk}/").json()

    def presort(self, pk):
        """分拣：状态 2 -> 3"""
        return self.client.request("POST", f"/asn/presort/{pk}/").json()

    def sorted(self, pk, asn_code, supplier, goods_data):
        """确认分拣数量：状态 3 -> 4
        goods_data: [{"goods_code": "A00001", "goods_actual_qty": 10}]
        """
        return self.client.request(
            "POST", f"/asn/sorted/{pk}/",
            json={"asn_code": asn_code, "supplier": supplier,
                  "goodsData": goods_data}).json()

    def move_to_bin(self, asn_code, bin_name, res_data):
        """上架到库位：PUT /asn/movetobin/（按 asn_code 批量上架，状态 4 -> 5）

        res_data: [{"goods_code": "A00001", "qty": 10}]
        注意：不能用 POST /asn/movetobin/{pk}/，那个 pk 是"明细 id"而非"单 id"，
        与 preload/presort/sorted 的 pk 语义不一致（接口设计缺陷）。
        """
        return self.client.request(
            "PUT", "/asn/movetobin/",
            json={"asn_code": asn_code, "bin_name": bin_name,
                  "res_data": res_data}).json()
    def get_detail(self, asn_code, goods_code=None):
        """查入库明细（按 asn_code 过滤，可选 goods_code）。"""
        body = self.client.request("GET", f"/asn/detail/?asn_code={asn_code}").json()
        for row in body.get("results", []):
            if goods_code is None or row.get("goods_code") == goods_code:
                return row
        return None
    def move_to_bin_post(self, detail_id, asn_code, goods_code, bin_name, qty):
        """单条上架（POST /asn/movetobin/{明细id}/，qty<=0 会报错，与批量 PUT 不同）。"""
        return self.client.request(
            "POST", f"/asn/movetobin/{detail_id}/",
            json={"asn_code": asn_code, "goods_code": goods_code,
                  "bin_name": bin_name, "qty": qty}).json()
