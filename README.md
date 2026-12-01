<p align="center">
  <img src="assets/preview.svg" alt="CTF 解题模式（Web）" width="820">
</p>

<h1 align="center">CTF 解题模式（Web）</h1>

<p align="center">把通用助手，切换成一个只打 Web 的 CTF 选手。</p>

<p align="center">
  <a href="LICENSE"><img alt="license" src="https://img.shields.io/badge/license-MIT-3fb950"></a>
  <img alt="dsh" src="https://img.shields.io/badge/tested%20on%20DSH-0.2.2--rc.5-38bdf8">
  <img alt="lang" src="https://img.shields.io/badge/%E8%AF%AD%E8%A8%80-%E7%AE%80%E4%BD%93%E4%B8%AD%E6%96%87-58a6ff">
</p>

> 只用于**你拥有授权的靶场、题目附件或自建环境**。禁止用于任何未授权的真实目标。

它做的事很具体：**接题先分诊，再侦察后打点；每条事实必须带证据；同一攻击类三次没进展就换类；
连续六轮没有新事实才允许停机。** 面向强网杯 / 长城杯这类「整站 / 整环境」的实战化 Web 题。

## 它长什么样

每轮结束它会强制输出一张状态卡，长这样：

```text
facts: /login 的 username 参数存在报错注入 —— 证据：sqlmap 输出 "back-end DBMS: MySQL >= 5.7"
       /admin 未鉴权可直接访问，返回 302 到 /login?next=/admin —— 证据：curl -i /admin 的 Location 头
tried: XSS —— ?q= 反射点被 htmlspecialchars 过滤，响应体里 <script> 显示为实体，排除
       LFI —— ?file=../../../../etc/passwd 恒返回 404 固定页，排除
next:  用 sqlmap --dump 取 users 表，确认管理员哈希能否复用
```

三条硬规则撑起这张卡：**没跑过的不许写进 facts**（只能记 observation）、
**同攻击类三次无进展必须换类**、**六轮无新增 facts 才停机**。

## 为什么是这套设计

不是拍脑袋写的，三条依据：

| 依据 | 结论 | 本预设怎么用 |
| --- | --- | --- |
| T3MP3ST v1→v4 对照实验 | 塞满攻击配方反而**降低**通过率；模型不是不会，是**太早放弃** | 只给攻击面**分类**，不给 payload 菜谱；把「停机」阈值拉高并强制换类 |
| EnIGMA（NYU/Princeton） | 工具接口与长输出压缩的收益大于提示词技巧 | 明确工具调用纪律 + 结果位裁剪（6000 字符） |
| Muteki / Heimdall | 事实要绑定**证据**，方向要记**死路** | 状态卡三栏强制格式，`facts` 必须附命令输出或文件行号 |

## 适用场景

主要面向 **强网杯 / 长城杯** 这类实战化比赛的 Web 题。它们和境外 Jeopardy 小题不是一个性质：

| 特征 | 表现 | 预设里的对策 |
| --- | --- | --- |
| 整站而非单点 | 给一套完整业务系统，要从业务流程里找洞 | 先画功能图标输入点，再决定打哪 |
| 环境型 | 给虚拟机镜像 / Docker，起不起来是第一道关 | 先解决环境与网络，再谈漏洞 |
| 多阶段链条 | 单个漏洞打不到底，要串两三步才有回显 | 状态卡记事实与死路，链条逐步拼 |
| 国产组件密集 | 通达、泛微、Shiro、Fastjson、Nacos 一类 | 专门一节【国产环境指纹】优先判 |
| 多题限时 | 同时开十几题，时间平均分 | 卡死 6 轮就切题，留卡片后半段再战 |

## 它解决什么

| 坑 | 表现 | 对策 |
| --- | --- | --- |
| 环境用错 | 在 WSL 里找不到 nuclei / java，命令白报错 | 环境清单写死为**本机实测**结果 |
| 引号地狱 | PowerShell → cmd → 工具三层转义 | 跨层一律先写 `.ps1`/`.bat`，出现引号报错立刻改脚本 |
| 上下文冲爆 | 一次 `curl` 把整页 HTML 灌进来 | 大响应先落盘再 `rg`；结果位裁剪阈值 6000 |
| 幻觉事实 | 「应该存在注入」被当成已确认前提 | `facts` 必须附证据，否则只能记为 observation |
| 反复换参数 | 同一个思路试十次 | 同攻击类 3 次无进展 → **换类**，不是换参数 |
| 过早放弃 | 「这题做不出来」 | 连续 6 轮无新增事实才允许停机，并说明卡在哪 |

## 环境依赖

预设里写死的是作者本机的实测环境，**换机器要改 `persona.prefix` 的【运行环境】段**。

| 组件 | 本预设假设的位置 | 用途 |
| --- | --- | --- |
| Web 工具集 | `D:\CTF-Web\bin`（已在 PATH） | sqlmap / ffuf / nuclei / feroxbuster / dirsearch / arjun / dalfox / commix / sstimap / ssrfmap / jwt / phpggc / ysoserial / shiro / jndi / githack / godzilla / hashcat / nmap / rg / jq / php / 7z |
| nuclei 模板 | `D:\CTF-Web\tools\nuclei-templates` | 指纹与 CVE 扫描 |
| 自带 Python | `D:\CTF-Web\python\python.exe` | requests / bs4 / Crypto / jwt / z3 / sympy / gmpy2 / pwn |
| Java 8 | `D:\CTF-Web\java\jdk8` | ysoserial / shiro / jndi / godzilla（系统默认 Java 17 会报错） |
| 本地复现 | phpstudy：PHP 7.3.4 + MySQL 5.7.26 | 本地验证 payload |
| 字典 | `D:\CTF-Web\wordlists\{web,sqli,xss,lfi,rce,xxe,passwords}` | 目录 / 参数 / 口令爆破 |
| 手册 | `D:\CTF-Web\README.md` | 4600+ 行 Web 手册，按章节号查，不许通读 |
| 备用 | WSL2 Ubuntu 24.04 | 只有 sqlmap / ffuf / gobuster / nmap / whatweb |

没有这套工具集也能用——把【运行环境】段改成你自己的即可，方法论文本与机器无关。

## 安装

前置：DeepSeek Harness **0.2.2 及以上**（实测于 `0.2.2-rc.5`），一个已有的 profile（默认 `desktop`）。

DSH 的 profile 用 `package.json` 里的 `dsh.profile.bundles` 决定加载哪些 bundle。
把这个仓库当成一个**本地 bundle** 链进去即可。

1）克隆到本地任意位置，例如 `D:\dsh-plugins\dsh-ctf-preset`：

```powershell
git clone https://github.com/1225455808/dsh-ctf-preset.git D:\dsh-plugins\dsh-ctf-preset
```

2）编辑 profile 的 `package.json`（Windows 默认在
`C:\Users\<你>\.dsh\profiles\desktop\package.json`）：

```jsonc
{
  "name": "dsh-profile-desktop",
  "private": true,
  "dependencies": {
    // 加这一行，路径指向上面克隆的位置
    "@local/dsh-ctf-preset": "link:D:/dsh-plugins/dsh-ctf-preset"
  },
  "dsh": {
    "profile": {
      "bundles": [
        "@deepseek-ai/dsh-base",
        "@deepseek-ai/dsh-web-app",
        "@local/dsh-ctf-preset" // 加进 bundle 列表（放在最后）
      ]
    }
  }
}
```

3）在 profile 目录里安装依赖，让软链生效：

```powershell
cd C:\Users\<你>\.dsh\profiles\desktop
pnpm install
```

4）**完整退出并重启 DSH**（预设注册表在进程启动时建树，只新开会话不够）。
新开会话时在预设里选「CTF 解题模式（Web）」。

## 解题循环

```mermaid
flowchart TD
    A[接题分诊<br/>复述题面 · 判题型 · 建目录] --> B[RECON<br/>指纹 / 暴露面 / 目录 / 端口 / WAF]
    B --> C[产出四项<br/>STACK · SURFACE · BUG-HYP · WHY]
    C --> D[挑一条假设验证<br/>先写清预期输出]
    D --> E{有命令输出支撑?}
    E -- 有 --> F[写进 facts<br/>附命令与关键输出]
    E -- 无 --> G[写进 tried<br/>说明为什么排除]
    F --> H{拿到 flag?}
    G --> I{同一攻击类<br/>3 次无进展?}
    I -- 是 --> J[换攻击类]
    I -- 否 --> D
    J --> D
    H -- 否 --> K{连续 6 轮<br/>无新增 facts?}
    K -- 否 --> D
    K -- 是 --> L[停机<br/>说明卡点与所需信息]
    H -- 是 --> M[复现 flag 来源<br/>给利用链与考点总结]
```

## 方法论

| 阶段 | 要求 |
| --- | --- |
| 开场分诊 | 接题先复述题面（地址/附件/flag 格式）、判题型（单点/整站/附件/混合）、建工作目录 |
| 赛事节奏 | 开赛先过题（每题 10 分钟只判指纹与入口）、按可审性排序、卡死 6 轮就切题留卡片 |
| 国产指纹 | OA / Java 框架 / 中间件 / Redis 等高频入口优先判；弱口令在确认无锁定时先跑一轮 |
| 红线 | 不打未授权目标；不搜原题与 writeup；不做破坏性操作；不编造 |
| RECON（必做） | 指纹 / 暴露面 / 目录文件 / 端口 / WAF，产出 STACK·SURFACE·BUG-HYP·WHY 四项 |
| 附件型题目 | 解包 → 判框架 → 静态审计（sink→source）→ 需要动态时本地起服务打 127.0.0.1 |
| 反隧道三定律 | 有反代先疑代理；版本钉死先查 CVE；源码"干净"说明在配置或第三方库 |
| 验证 | 一次一条假设，先写清「验证什么、预期什么」，失败记死路 |
| 每轮结束 | 状态卡：`facts`（附证据）/ `tried`（已排除）/ `next`（唯一实验） |
| 换类规则 | 同一攻击类连续 3 次无进展 → 换攻击类，不许换参数重试 |
| 停机 | 连续 6 轮无新增事实 → 停机并说明卡点、需要什么信息 |
| 多题 | 每题独立目录与状态卡，绝不混用；方向多于三条用 `todo_write` 外置假设 |
| 子代理 | 只在**真能并行**时派：并行侦察、互斥假设、只读复核；链式利用与共享会话不派 |
| 交付 | 先结论（flag / 利用链）再分步推导；flag 必须用一条命令复现来源 |

## 目录结构

```
dsh-ctf-preset/
├── package.json        # bundle 清单，dsh.bundle.patch 指向 patch 文件
├── cordis.patch.yml    # 预设本体：一个 insert 的 dsh-agent-preset
├── CHANGELOG.md
├── assets/
│   ├── preview.svg     # 封面图（README 顶部）
│   └── preview.png     # 同款 1280×640，可上传为仓库 Social preview
└── README.md
```

`cordis.patch.yml` 做的事：

1. `insert` 一个 `@deepseek-ai/dsh-agent-preset`，`id: ctf`，显示名「CTF 解题模式（Web）」；
2. 挂 `persona`（系统提示词：环境清单 / 工具纪律 / 侦察流程 / 攻击面分类 / 状态卡 / 输出要求）；
3. 挂工具：`time-context`、`tool-pwsh`(Win) / `tool-bash`(Linux)、`tool-fs`、`tool-fs-search`、
   `tool-jobs`、`tool-web`、`tool-ask-user`、`tool-todo`；
4. 挂 `delegation` 组（`tool-subagent` + `tool-subagent-control`），用于并行侦察与只读复核，
   配了配额（同题并发 ≤3、累计 ≤8）和「不派清单」；
5. 挂 `compaction` 组（`tool-result-pruner` 阈值 6000 / 头 3000 / 尾 1000），
   防止一次大响应把上下文打穿。

## 免责声明

本项目只包含提示词与 Agent 配置，不含任何攻击载荷、漏洞利用代码或目标信息。
使用者需自行确保其行为符合当地法律及靶场授权范围。作者不对任何滥用负责。

## License

[MIT](LICENSE) © 2026 [1225455808](https://github.com/1225455808)

可自由使用、修改、分发，保留版权声明即可。

