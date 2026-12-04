# GreaterWMS 接口自动化测试

基于 **Python + pytest + requests** 的 [GreaterWMS](https://github.com/GreaterWMS/GreaterWMS)（开源仓储管理系统，Django + Vue）接口自动化回归测试框架。

## 项目亮点

- **接口覆盖约 95%**：OpenAPI 205 个接口，自动化覆盖 196 个
- **193 条用例**：覆盖认证、商品/主数据 CRUD、入库(ASN)六步状态机、出库(DN)七步状态机、库存、盘点、扫码、文件导入导出、越权与异常边界
- **数据自恢复**：会话级快照 + 追加表清理，回归后数据库自动还原，可无限次重复执行
- **缺陷留证**：19 条缺陷通过 xfail 机制自动化留证（17 个缺字段/空body/类型错 500 崩溃、上架/移库不存在库位 500）
- **Allure 报告**：中文 story + 步骤 + 失败自动附响应体

## 技术栈

Python · pytest · requests · allure-pytest · sqlite3

## 目录结构

```
greaterwms-api-test/
├── config/            # 环境配置（BASE_URL、DB 路径、账号、种子数据）
├── common/            # HTTP 客户端 + 业务断言
├── api/               # 业务接口封装（登录/入库/出库/库存）
├── testcases/         # 测试用例（14 个模块，193 条）
├── pytest.ini
└── requirements.txt
```

## 快速开始

1. 启动被测系统 GreaterWMS（Django 服务，默认 8008 端口，需注册 tester 账号 Aa123456）
2. 安装依赖：pip install -r requirements.txt
3. 运行：pytest
4. 生成报告：pytest --alluredir=allure_results 然后 allure serve allure_results

## 设计说明

- **鉴权**：登录返回 openid 作为 token，通过 token 请求头传递；写接口另需 Operator 头（员工 id）
- **错误处理**：本项目所有错误返回 HTTP 200，错误信息在 body（status_code: 500 或 code 字段），断言需看 body 而非 HTTP 状态码
- **状态机**：入库 ASN（1→2→3→4→5）、出库 DN（1→2→3→4→5→6）
- **数据清理**：SNAPSHOT_TABLES 全量快照恢复 + APPEND_TABLES 按 id 删除新增

## 主要缺陷（共 30 条，其中 19 条 xfail 自动化留证）

- 17 个模块/接口缺字段、空 body、数字字段传字符串时返回 500 崩溃（应为 400 校验错误）
- 上架、移库到不存在库位返回 500（NoneType 未判空）
- 上传覆盖接口破坏性清空重导、无二次确认
- 出库/入库 PUT 更新要求客户端回传 openid（非业务字段）
- 盘点差异只记录、无调整动作（业务闭环缺失）
- 业务校验错误返回 status_code:500 而非 400（错误码语义）
