<p align="center">
  <img src="assets/preview.svg" alt="CTF 解题模式（Web）" width="820">
</p>

<h1 align="center">CTF 解题模式（Web）</h1>

<p align="center">把通用助手，切换成一个只打 Web 的 CTF 选手。</p>

<p align="center">
  <a href="LICENSE"><img alt="license" src="https://img.shields.io/badge/license-MIT-3fb950"></a>
  <img alt="dsh" src="https://img.shields.io/badge/tested%20on%20DSH-0.2.2--rc.5-38bdf8">
  <img alt="lang" src="https://img.shields.io/badge/%E8%AF%AD%E8%A8%80-%E7%AE%80%E4%BD%93%E4%B8%AD%E6%96%87-58a6ff">
  <a href="https://github.com/1225455808/dsh-ctf-preset/actions/workflows/validate.yml"><img alt="validate" src="https://github.com/1225455808/dsh-ctf-preset/actions/workflows/validate.yml/badge.svg"></a>
</p>

> 只用于**你拥有授权的靶场、题目附件或自建环境**。禁止用于任何未授权的真实目标。

它做的事很具体：**接题先分诊，再侦察后打点；每条事实必须带证据；同一攻击类三次没进展就换类；
连续六轮没有新事实才允许停机。** 面向强网杯 / 长城杯这类「整站 / 整环境」的实战化 Web 题。

## 它长什么样

每轮结束它会强制输出一张状态卡，长这样：

```text
lock:  这题在考「反代路径归一化 + 鉴权缺失」的组合；flag 大概率在 admin 后台的导出接口里
facts: /login 的 username 参数存在报错注入 —— 证据：sqlmap 输出 "back-end DBMS: MySQL >= 5.7"
       /admin 未鉴权可直接访问，返回 302 到 /login?next=/admin —— 证据：curl -i /admin 的 Location 头
tried: XSS —— ?q= 反射点被 htmlspecialchars 过滤，响应体里 <script> 显示为实体，排除
       LFI —— ?file=../../../../etc/passwd 恒返回 404 固定页，排除
next:  用 sqlmap --dump 取 users 表，确认管理员哈希能否复用
```

四条规则撑起这张卡：**没跑过的不许写进 facts**（只能记 observation）、
**`lock` 超过三轮没更新就说明还没想清楚考点**、**同攻击类三次无进展必须换类**、
**六轮无新增 facts 则写交接简报 handoff.md 而不是硬撑**。

`lock` 这一栏是跟 [Heimdall](https://github.com/QiantangCredit/heimdall-agent) 学的——它把
「这题在考什么 / 卡在哪 / flag 大概率在哪」当成一等公民，比只有 facts 更能防止闷头试参数。

## 为什么是这套设计

它参考了几份公开工作，但**先说清楚哪些是真借鉴、哪些只是我自己拍的**：

| 来源 | 原文实际说了什么 | 本预设做了什么 | 差距 |
| --- | --- | --- | --- |
| T3MP3ST v1→v4（作者自测，n=18，单次运行） | 删掉配方且无强制：9/18 → ~0/6；**加回代码级 floor**（第 20 轮前拒绝提交 `FLAG: UNKNOWN`）后回到 10/18 | 只给攻击面分类不给配方；把停机阈值放宽 | **没有实现那个 floor**。它靠 harness 拒绝，我只有一句提示词。所以「别太早放弃」在这里是劝告，不是机制 |
| EnIGMA（ICML 2025） | 贡献是 Interactive Agent Tools（调试器、远程连接）；摘要里没有「长输出压缩」的对照结论 | 借用了「工具接口比提示词重要」的直觉 | 我们只改了裁剪阈值，没有可对照的证据说明它有用 |
| Muteki / Heimdall（同类 DSH/独立 agent 项目，非论文） | Muteki 用黑板 + 工具级证据门；Heimdall 用 Observer 把探索收成 CONFIRMED / LOCK / ANGLES / TENSION 的短图，回灌下一轮（**其提示词全部开源**） | 吸收 `lock` 判断栏、矛盾自检、交接简报，以及爆破节流（并发 4、deny 后 0.3–0.5 秒、超时整面停 10 秒） | 机制仍是提示词：它们有代码强制与独立进程，我们没有 |

一句话：**方法论是参考来的，可执行性是我自己补的，数据是我没有的。** 详见下面的「已知限制」。

### 具体借了谁什么

| 借的 | 出自 | 落地形态 |
| --- | --- | --- |
| 「先想清楚这题在考什么」放第一句 | Heimdall solver protocol | 角色与边界第一行 |
| `LOCK` 判断栏 | Heimdall 的 `<heimdall-map>` | 状态卡第一栏 `lock:` |
| 矛盾自检（两句不能同时成立） | Heimdall 的 `TENSION` | 「两条自检」第一条 |
| 交接简报而非硬撑 | Heimdall 的 brief-summarizer | 六轮无进展写 `handoff.md` |
| 爆破节流 | Heimdall 的 `<dict>` 纪律 | 工具纪律第 8 条 |
| 「事实必须带证据」 | Muteki 的证据门 | 状态卡 `facts` 栏 |
| 攻击面分类而非配方 | T3MP3ST v4 | 攻击面分类节 |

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

预设里写死的是作者本机的实测环境，**换机器只改 `persona.prefix` 顶部的【本机路径】，5 行**。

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

没有这套工具集也能用——改掉【本机路径】那 5 行即可，方法论部分与机器无关。

## 已知限制（决定装不装之前先看这个）

1. **所有「硬规则」都是提示词约束，不是机制强制。** 宿主没有计数器、没有拒绝通道。模型可以在上下文压力下违反「三次换类」「六轮停机」，而且**外人无法验证它有没有照做了**。想要机制级约束，得写插件。
2. **环境是作者机器的快照，但只集中在 5 行。** persona 顶部有一段【本机路径】，换机器只改这 5 行，
   正文其余部分都按名字引用它，不会散落一地。
3. **真正撑起它的资产不在这个仓库里。** 4600 行手册、字典、payload 库都在作者本机。没有它们，这套提示词只剩方法论，工具调用会大量撞墙。仓库自带 `reference/web-checklist.md` 是精简替代，但远不如原手册。
4. **没有任何对照实验。** 仓库里没有一个题号、一次解出率、一组消融。说它比裸模型好，目前只是作者的主观判断，不是数据。
5. **只在 Windows + DSH `0.2.2-rc.5` 上验证过。** Linux 上 persona 里的 PowerShell 部分不适用（工具行的 `!!js` 判断会切到 bash，但提示词不会自动改写）。
6. **`browser_*` 工具依赖 profile 里已装 `dsh-browser`**，否则 DOM XSS 那一步直接跳过。

## 安装

前置：DeepSeek Harness **0.2.2 及以上**（实测于 `0.2.2-rc.5`），以及可用的 `dsh` CLI。

### 推荐：用 `dsh plugin` 装（官方路径）

`dsh plugin` 会自己完成包安装，并把组合包追加进 profile 的 `dsh.profile.bundles`，不用手改 JSON：

```powershell
dsh plugin --profile desktop add github:1225455808/dsh-ctf-preset
```

装完**完整退出并重启 DSH**，新开会话在预设里选「CTF 解题模式（Web）」。

> **profile 名要对**：桌面端用的是 `desktop`。很多示例写 `--profile web`，那是另一个 profile，
> 装进去桌面端看不到。
>
> **不需要授权构建脚本**：从 GitHub 安装拉的是源码，但本包是纯 YAML + JSON，没有 `prepare`/`build`，
> 所以不会触发 pnpm 的 `allowBuilds` 确认。

> 说明：作者机器上只有桌面端、没有 `dsh` CLI，这条命令**没有在实机验证过**，是照官方文档
> 《打包与安装插件》写的。失败时用下面的手动方式。

### 备选：手动 link（CLI 不可用时）

1）克隆到本地任意位置，例如 `D:\dsh-plugins\dsh-ctf-preset`：

```powershell
git clone https://github.com/1225455808/dsh-ctf-preset.git D:\dsh-plugins\dsh-ctf-preset
```

2）编辑 profile 的 `package.json`（Windows 默认在
`C:\Users\<你>\.dsh\profiles\desktop\package.json`）：

```json
{
  "name": "dsh-profile-desktop",
  "private": true,
  "dependencies": {
    "@local/dsh-ctf-preset": "link:D:/dsh-plugins/dsh-ctf-preset"
  },
  "dsh": {
    "profile": {
      "bundles": [
        "@deepseek-ai/dsh-base",
        "@deepseek-ai/dsh-web-app",
        "@local/dsh-ctf-preset"
      ]
    }
  }
}
```

把 `link:` 后面换成你实际克隆到的目录（**反斜杠要写成 `/`**），并把包名加进 `bundles` 数组。
注意这是**合法 JSON**，`package.json` 里不能有 `//` 注释，否则 DSH 直接起不来。

3）在 profile 目录里安装依赖，让软链生效：

```powershell
cd C:\Users\<你>\.dsh\profiles\desktop
pnpm install
```

4）**完整退出并重启 DSH**（预设注册表在进程启动时建树，只新开会话不够）。
新开会话时在预设里选「CTF 解题模式（Web）」。

## 换到你的机器

persona 顶部只有这一段需要改：

```text
【本机路径（换机器只改这一段，5 行）】
  工具集根目录 : D:\CTF-Web
  自带 Python  : D:\CTF-Web\python\python.exe
  Java 8       : D:\CTF-Web\java\jdk8\bin\java.exe
  私有手册     : D:\CTF-Web\README.md          ← 没有就删掉这一行
  解题工作区   : D:\ctf-workspace\web\<slug>\
```

改法二选一：

- **直接改你 clone 下来的 `cordis.patch.yml`**——自用最省事，但注意 `git pull` 会覆盖
- **fork 一份再改**——长期维护推荐

### 为什么不做成两个 variant 文件

DSH 的 patch 语义是「按行**整体替换** `config`」，不是深合并。所以：

- 两个变体插同一个 preset id → 后者完全覆盖前者，等于白写
- 插两个不同的 id → 要把 7KB 的 persona 复制两份，改一处忘一处，长期必然写漂

因此选择「一个文件 + 一段显式路径块」：代价是换机器要改 5 行，收益是永远不会出现两份不同步的提示词。

### 路径不存在时会怎样

开场第 4 步先探测本机工具，缺什么用等效替代；私有手册不存在就只用仓库自带的
[`reference/web-checklist.md`](reference/web-checklist.md)。**不会崩，但会比作者本机笨一些**——
这就是「已知限制」里说的那部分。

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
| 每轮结束 | 状态卡：`lock`（考点判断）/ `facts`（附证据）/ `tried`（已排除）/ `next`（唯一实验） |
| 换类规则 | 同一攻击类连续 3 次无进展 → 换攻击类，不许换参数重试 |
| 卡住时 | 连续 6 轮无新增事实 → 写交接简报 `handoff.md`（LOCK / CONFIRMED / ANGLES）再说明卡点 |
| 多题 | 每题独立目录与状态卡，绝不混用；方向多于三条用 `todo_write` 外置假设 |
| 子代理 | 只在**真能并行**时派：并行侦察、互斥假设、只读复核；链式利用与共享会话不派 |
| 交付 | 先结论（flag / 利用链）再分步推导；flag 必须用一条命令复现来源 |

## 目录结构

```
dsh-ctf-preset/
├── package.json                # bundle 清单，dsh.bundle.patch 指向 patch 文件
├── cordis.patch.yml            # 预设本体：一个 insert 的 dsh-agent-preset
├── CHANGELOG.md
├── assets/
│   ├── preview.svg             # 封面（README 顶部）
│   └── preview.png             # 同款 1280×640，可上传为仓库 Social preview
├── reference/
│   └── web-checklist.md        # 可移植的通用清单，不依赖本机资产
├── scripts/
│   └── validate_preset.py      # 结构与清单校验（CI 也在跑）
├── eval/
│   └── README.md               # 对照实验协议（尚无数据）
├── .github/workflows/
│   └── validate.yml            # 每次 push 自动校验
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

## 排障

| 现象 | 原因与处理 |
| --- | --- |
| DSH 起不来 | profile 的 `package.json` 写坏了（最常见：把说明文字当注释粘了进去）。用任意 JSON 校验器过一遍 |
| 预设下拉里没有它 | `dsh.profile.bundles` 里没加包名，或没跑 `pnpm install` |
| 预设「加载失败」 | 插件名与当前 DSH 版本对不上。`engines.dsh` 只声明范围不做事后校验，升级 DSH 后请对照 `CHANGELOG` 重核对插件名 |
| 工具全报「找不到命令」 | 这是环境差异不是装错。跑开场第 4 步的探测命令，按实际存在的工具干活 |
| 改了提示词不生效 | 已存在的会话保留启动时的版本，必须新开会话；改了 bundle 文件还要重启 DSH |
| 想确认改动没写坏 | `python scripts/validate_preset.py`（需要 PyYAML） |

## 免责声明

本项目只包含提示词与 Agent 配置，不含任何攻击载荷、漏洞利用代码或目标信息。
使用者需自行确保其行为符合当地法律及靶场授权范围。作者不对任何滥用负责。

## 收录声明

本项目授权 [DSH Plugin](https://dsh-plugin.org/) 收录本仓库，并在该站展示插件信息。

> 这一行是第三方社区市场（dsh-plugin.org）的收录前置条件。如果你不想被收录，删掉本节即可，不影响使用。

## License

[MIT](LICENSE) © 2026 [1225455808](https://github.com/1225455808)

可自由使用、修改、分发，保留版权声明即可。

