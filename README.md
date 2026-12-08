# GEWU API · 格物接口

只公开一件事：**接口契约**。九个 HTTP 路由、四个 MCP 工具、一张 A2A 名片。实现、判据、价基、供方数据、模型矩阵内容都不在这里。

- 线上文档：<https://fnhiq23.github.io/lattice-api/>
- 本仓只读：`openapi.json` / `manifest.json` / `agent-card.json` / `health.json`
- 服务实际运行在 `http://127.0.0.1:8787`（本地回环，不对外）

## 一、九个路由

| 方法 | 路径 | 用途 |
|---|---|---|
| GET | `/health` | 存活与版本 |
| GET | `/openapi.json` | 本契约自身 |
| GET | `/v1/manifest` | MCP 工具清单与输入 schema |
| GET | `/v1/agent-card` | A2A AgentCard（身份/能力/技能） |
| GET | `/v1/registry` | 模型矩阵（**仅本地服务返回**，本仓不含数据） |
| POST | `/v1/quote` | 五工艺报价 |
| POST | `/v1/route` | 择模 |
| POST | `/v1/solve` | 求解 |
| POST | `/v1/ask` | 自然语言进 → 报价或明确拒绝（四出口） |
| GET | `/chat` | 浏览器对话页面 |
| POST | `/v1/mcp` | JSON-RPC 2.0（MCP） |

## 二、四个 MCP 工具

`quote` / `route` / `solve` / `list_models`。

握手顺序：`initialize` → `notifications/initialized` → `tools/list` → `tools/call`。未知工具返回 `-32602`；工具执行失败返回 `result.isError=true`，不是协议错误。

## 三、错误包

```json
{"ok": false, "request_id": "…", "error": {"code": "E_QUOTE_INPUT", "message": "…"}}
```

状态码：400 参数 / 404 未知路径 / 405 方法不允许 / 413 体过大 / 422 语义不合法 / 500 内部错误。

## 四、边界（请先读）

1. **本仓不是实现**。没有算法、没有阈值、没有成本模型、没有供方报价、没有模型评测数据。
2. **不代签**。任何需要人类签核的动作（对外出包、合同、付款）不提供接口。
3. **公共层无运行时**。GitHub Pages 是静态托管；`POST` 只能打本地服务。
4. **商标**。`格物` / `GEWU` 为项目标识；`Lattice` 仅为内部代号，与 Anduril Lattice™ 无关，不在本仓对外使用。

## 五、10 秒跑通（演示桩，零依赖）

```bash
printf '%s\n' '{"jsonrpc":"2.0","id":1,"method":"initialize"}' \
  '{"jsonrpc":"2.0","id":2,"method":"tools/list"}' | python3 stub/gewu_stub.py
```

`stub/gewu_stub.py` 是 **契约演示桩**：命中 `samples.json` 的 9 条输入就回放真实返回，命不中回 `E_NOT_DEPLOYED`，不做真实计算。它存在的唯一目的，是让任何人 10 秒内验证自己的客户端解析对不对。

## 六、3 分钟调通（已实测）

```bash
PORT=8787 python3 -m api.service     # 只绑 127.0.0.1
curl -s http://127.0.0.1:8787/health # {"ok": true, "version": "1.0.0", "routes": 9}

curl -s -X POST http://127.0.0.1:8787/v1/quote \
  -H 'content-type: application/json' \
  -d '{"process":"laser","qty":10,"w":120,"h":80,"t":2,"holes":6,"hole_d":5,
       "bends":2,"volume_mm3":19200,"mass_kg":0.15,"material_cny_kg":6.5}'
# → unit_cny 1.72 / batch_cny 22.53 / setup_cny 4.0 / lead_days 3
```

`quote` 的 11 个必填字段：`process qty w h t holes hole_d bends volume_mm3 mass_kg material_cny_kg`。

MCP 一侧（标准库即可）：

```python
import json, urllib.request
def rpc(method, params=None, _id=1):
    body = json.dumps({"jsonrpc":"2.0","id":_id,"method":method,"params":params or {}}).encode()
    req = urllib.request.Request("http://127.0.0.1:8787/v1/mcp", data=body,
                                 headers={"content-type":"application/json"})
    return json.load(urllib.request.urlopen(req, timeout=10))
rpc("initialize"); rpc("tools/list", _id=2)
r = rpc("tools/call", {"name":"quote","arguments":{"process":"laser","qty":10,"w":120,"h":80,"t":2,
     "holes":6,"hole_d":5,"bends":2,"volume_mm3":19200,"mass_kg":0.15,"material_cny_kg":6.5}}, _id=3)
```

四种失败：`422 E_BAD_ARGS`（少字段）、`400 E_JSON`（body 非法/漏 content-type）、`200 + data.ok=false + P_UNKNOWN`（工艺名错，业务层拒绝）、`200 + -32602`（MCP 工具名错）。

## 七、机器可读入口

`probe.json`（静态探针：9 路由 / 4 工具 / 契约 sha256）、`server.json`（MCP 服务器描述，stdio + streamable-http）、`llms.txt`（给模型的纯文本摘要）、`samples.json`（9 条实测样本，含一条 `P_MOQ` 拒绝）、`sitemap.xml`、`robots.txt`。

## 八、许可

契约文件（`*.json`、本 README、`index.html`）按 MIT 授权，便于任何人实现兼容客户端。**该许可不覆盖任何未在此仓发布的实现、数据与文档**，也不授予商标使用权。详见 `NOTICE.md`。

## 九、引用

```
格物 GEWU · API v1 · 2026-12-09 · https://fnhiq23.github.io/lattice-api/
```
## 公开运行时（已上线）

```
https://api.gewu-quote.workers.dev
```

`GET /health` · `POST /v1/quote` · `POST /v1/mcp`（JSON-RPC 2.0，工具 `quote`）

```bash
curl -s https://api.gewu-quote.workers.dev/v1/quote \
  -H 'content-type: application/json' \
  -d '{"process":"laser","qty":10,"w":400,"h":300,"t":1.5,"holes":4,"hole_d":8,
       "bends":1,"volume_mm3":179698.41,"mass_kg":1.411,"material_cny_kg":11.4}'
# → {"ok":true,"data":{"unit_cny":22.58,"batch_cny":231.09,"lead_days":3,...}}
```

只读计算：不签核、不下单、不收款。限流 60 次/分/IP。
完整九路由与需要客户数据的部分仍在私有网关，不在公网。
