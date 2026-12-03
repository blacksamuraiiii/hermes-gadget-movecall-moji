# 设计：让 moji 板接到 DSH（`feat/dsh-gadget` 分支）

> 背景：小墨的纯表情固件已经能把脸画出来并接受 `emote`（真机 `firmware=0.6.0 caps.face=emoji`，2026-12-03 实测）。
> 它当前只认 Hermes 网关。本分支要做的是：在同一块板、同一套固件、同一个 relay 上，让板子能指向 DSH，
> 并把 DSH 的授权、提问、轮次结束变成傻、震惊、星星眼三张提醒脸。

## Goal

板子在 USB 链路上可被 DSH 驱动：DSH 的授权请求出傻脸、提问出震惊脸、一轮办完出 5 秒星星眼，agent 可主动点任意一张脸。Hermes 侧行为不变，两边可随时切换。

## 定调（2026-12-03 用户逐条拍板）

1. 不新开仓库。在老仓库开分支 `feat/dsh-gadget`，DSH 插件作为子包进这条路。
2. 接入选择面板内嵌 relay（`usb_relay.py` 加 `--ui-port`），不由独立进程做切换。
3. 装 DSH 插件由用户自己跑安装命令，`~/.dsh` 不碰。
4. 首版只出脸，不做声音 cue。
5. 授权只旁听，一律 `next()`，插件永不代答。
6. 切换允许随时做，接受板子断一两秒并闪「连接中」。
7. 设备密钥明文存 `devices.json`，靠 `.gitignore` 兜。

## 现状（已实测，非推断）

| 事实 | 证据 |
|---|---|
| 板子 USB 走 SLIP 帧，relay 转 WS | `tools/usb_relay.py:10-15` 帧格式表 |
| relay 的 target 可配 | `tools/usb_relay.py:557` `--target`，默认 `ws://127.0.0.1:8765` |
| `relay_start.ps1` 把 target 写死 8765 | `tools/relay_start.ps1:35` |
| 板子上报 `caps.face=emoji`、`firmware=0.6.0` | 真机 hello，2026-12-03 16:08 |
| 二十个脸名与 `emote` 消息 | `docs/protocol.md:446-469`、`firmware/core/src/app.cpp:1886` |
| 板子只有一个 BOOT 键 | `firmware/esp32/main/board.cpp:1742` |
| 一轮对话 = 1 turn、多 step | 本会话日志 `turn/start` 1 次、`step/start` 22 次、`turn/end` 1 次 |
| 审批是 waterfall | `dsh-user-approval` README 第 32 行 |
| 提问走 `ctx.userQuestions`，`intent: approval` 也走它 | `dsh-user-questions` README 第 12、31 行 |

## 架构

```
板子 ──SLIP/USB──> usb_relay.py ──WS──> 服务端
                    │                    ├─ Hermes: plugin/hub.py（8765，不动）
                    └─ 面板选 target ────┴─ DSH: dsh/ 插件（8766）
```

一块板只能占一个 COM 口，所以切换只能由持有该口的 relay 自己做。

## 任务

### T0 前置验证：Cordis Host 插件能否监听端口（阻塞项）

- 做什么：写一个最小 Host 插件，`http.createServer().listen(8766)`，看能否起来、端口是否真的监听。
- 为什么先做：整个方案假定插件能当 WS 服务端。这一条不成立，架构要改成「插件只做事件转发 + 独立服务端进程」。
- 验收：`netstat` 看到 8766 监听，`curl /status` 有响应。
- 失败退路：插件内 `fetch('http://127.0.0.1:8767/push')` 把事件推给独立 Node 服务端，WS 仍在独立进程。代价是多一个进程和一次本地 HTTP 往返。

### T1 relay 接入选择面板

- 文件：`tools/usb_relay.py`（加参数与一个 HTTP 服务）、`tools/relay_start.ps1`（默认参数）
- 改动：
  - 新增 `--ui-port`（默认关闭；给了才起面板）
  - 页面：当前 target、WS 连接状态、板子在线状态、两个按钮（Hermes / DSH）
  - 切换动作：关闭当前 WS → 改 target → 重连目标；板子侧由固件自己的重连逻辑跟上来
  - 面板也提供「自定义 target」输入框
- 验收：面板点 DSH，relay 日志出现新的 target 与 `relay connected`；`relay.log` 里 `ws ws://127.0.0.1:8766/gadget connected`。

### T2 DSH 插件骨架

- 目录：`dsh/`（ESM Node 包）
  - `dsh/package.json` — `name: dsh-gadget-moji`，cordis 插件入口
  - `dsh/cordis.patch.yml` — 插入插件条目与 config
  - `dsh/index.js` — WS 服务端：`hello → challenge → auth → welcome`、`ping/pong`、`emote` 下发
  - `dsh/README.md` — 装法与边界
  - `dsh/devices.json` — 运行产物，`.gitignore` 排除
- 复用：`tools/gadget-ws-probe/server.js` 的握手逻辑（已验证），改成 Cordis 生命周期（`ctx.effect` 承载监听与关闭）。
- 验收：板子连上后服务端打 `caps.face=emoji`；`/emote?look=happy` 板子摇沙锤。

### T3 DSH 事件 → 提醒脸

- 订阅点：
  - `approval/request` waterfall 监听器 → 发 `silly` 8 秒，然后 `next()`（绝不返回值）
  - `ctx.userQuestions` 的 `ask()` 请求 → 发 `shocked` 8 秒；答案由 Web UI 给，插件不参与
  - turn 结束 → 发 `excited` 5 秒
- 工具：`gadget_face(look, seconds)`，enum 列全二十态，供 agent 主动点脸
- 边界：只发 `emote`，不发 `prompt`/`choice`/`display`——纯表情板不广告这些能力，发了也会被丢。
- 验收：触发一次审批（例如让它跑一条会撞沙箱的命令），板子出傻脸，同时 Web UI 的审批框照常出现。

### T4 文档与变更记录

- `docs/connect-dsh.md`（新指南），并注册到 `site/scripts/docs.mjs` 的导航与搜索——该脚本会校验 `docs/` 顶层每个 md 是否注册。
- `CHANGELOG.md` 补一条；先确认本 fork 用的是 `## Unreleased` 还是自己的段。
- `notes/验收-DSH-emoji实测.md` 记真机结果。

### T5 安装与真机验收

安装走用户手动：退出桌面版 → 一条命令装 `dsh/` → 重开。装完按 T3 验收。

## 文件清单

| 文件 | 动作 |
|---|---|
| `tools/usb_relay.py` | 改：加 `--ui-port` 与面板 |
| `tools/relay_start.ps1` | 改：默认参数带上面板端口 |
| `dsh/`（新目录） | 增：DSH 插件包 |
| `docs/connect-dsh.md` | 增：接入指南 |
| `site/scripts/docs.mjs` | 改：注册新指南 |
| `CHANGELOG.md` | 改：一条变更 |
| `.gitignore` | 改：排除 `dsh/devices.json` |
| `notes/设计-DSH-emoji插件.md` | 本文件 |

## 验收口径

1. 板子经 relay 指到 DSH，`/status` 显示 `state: ready`、`caps.face=emoji`。
2. 面板在 Hermes 与 DSH 之间切换，全程不超过 3 秒回到 `online`。
3. 授权、提问、轮次结束三种情形各出对应提醒脸，且 Web UI 的原有交互不受影响。
4. `gadget_face` 工具可让 agent 点任意一张脸，非法名字被拒。
5. 拔掉板子，插件不崩、不刷错误；插回自动重连。

## 不收录

- 语音上行、播报、TTS：DSH 侧无 TTS，板端 TTS 走 muse 上游，属另一条线。
- 配对审批流程、profile 切换、仪表盘、OTA、图片。
- 多设备管理：协议允许多台，首版只验一台。

## 风险与开放问题

1. **端口监听未验证**（T0）。这是唯一会推翻架构的风险。
2. **`ctx.userQuestions` 的事件形态未确认**：文档写的是服务方法，插件要拿到「有人提问了」这一时刻，可能需要读投影或监听事件。T3 开工前先查。
3. **Cordis 事件名未确认**：`turn/end` 是会话日志里的记录类型，Cordis 中的事件名待查。
4. **安装窗口**：`~/.dsh` 在 workspace 外，插件装法要用户手动执行，且桌面版运行时 profile 被独占。
5. **单键板**：BOOT 键只做唤醒/取消，不做选择。提醒脸只负责把人叫回电脑。
6. **第三方依赖**：`ws` 若随仓库走，按 `CONTRIBUTING.md:42`、`:63` 要在 `THIRD_PARTY_NOTICES.md` 与 `LICENSES/` 登记；也可以改成本机 `npm i ws` 而不入库。
