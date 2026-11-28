# CTF 解题模式（DSH Agent Preset）

给 [DeepSeek Harness](https://github.com/deepseek-ai) 用的一个 **Agent 预设（preset）bundle**：
把默认的通用助手切换成一个「CTF 队长」人格——固定解题流程、固定工具纪律、强制写状态卡，
避免模型在靶场里东试一下西试一下地烧时间。

> 只用于**你拥有授权的靶场、题目附件或自建环境**。禁止用于任何未授权的真实目标。

## 它解决什么问题

直接用通用 Agent 打 CTF，最费时间的往往不是难题，而是这些：

- 命令在 Windows / WSL 之间来回横跳，引号转义炸掉，半天调不通一条命令；
- 下载卡在 20 KB/s 的源上「等等看会不会变快」；
- 同一个思路失败后换个参数再试十次；
- 上下文被几万行无上限的日志冲爆；
- 讲了一堆可能性，但没有一句是**已经验证过**的事实。

这个预设把这些都写成了硬约束（见 `cordis.patch.yml` 里的 persona 前缀），
核心是三条：**一次只做一个实验**、**每轮写状态卡（facts / tried / next）**、
**连续三次没有新事实就停机**。

## 前置要求

- 一个可用的 DSH 安装（`dsh` CLI 或桌面端均可）
- 一个已有的 profile（默认 `desktop`）
- Linux 侧工具链（可选，但预设里按已装好写的）：WSL2 + Ubuntu，
  `pwntools / gdb / radare2 / z3 / pycryptodome / gmpy2 / binwalk / tshark / sqlmap / ffuf / hashcat` 等

## 安装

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

4）重启 DSH。新建会话时在预设选择里应该能看到 **「CTF 解题模式」**。

### 换成你自己的路径

预设的 persona 里写死了一套工作区约定（作者本机的）：

| 约定 | 值 |
| --- | --- |
| 解题工作区 | `D:\ctf-workspace\<category>\<slug>\` |
| 临时文件 | `D:\ctf-workspace\tmp\` |
| Linux 命令 | `wsl -d Ubuntu -- bash -lc "..."` |

换机器只需要改 `cordis.patch.yml` 里 `persona.prefix` 的【运行环境（硬约束）】那一段，
其余方法论部分与机器无关。

## 目录结构

```
dsh-ctf-preset/
├── package.json        # bundle 清单，dsh.bundle.patch 指向 patch 文件
├── cordis.patch.yml    # 预设本体：一个 insert 的 dsh-agent-preset
└── README.md
```

`cordis.patch.yml` 做的事：

1. `insert` 一个 `@deepseek-ai/dsh-agent-preset`，`id: ctf`，显示名「CTF 解题模式」；
2. 里面挂 `persona`（系统提示词，方法论 + 工具纪律 + 各方向清单 + 输出要求）；
3. 挂一组工具：`time-context / tool-pwsh(win) / tool-bash(linux) / tool-fs / tool-fs-search /
   tool-jobs / tool-web / tool-ask-user / tool-todo`；
4. 挂 `compaction` 组（含 `tool-result-pruner`，阈值 8192 字符、头 4096 / 尾 1024），
   防止长日志把上下文打穿。

## 方法论速览

| 阶段 | 要求 |
| --- | --- |
| 动手前 | 一句话写清「这条实验验证什么假设、预期看到什么」 |
| 每轮结束 | 状态卡：`facts`（附来源）/ `tried`（已排除）/ `next`（唯一下一步） |
| 失败 2 次 | 不是换参数，是**换策略**（换镜像 / 换工具 / 换思路） |
| 连续 3 轮无新事实 | 停机，输出状态卡并说明卡在哪 |
| 报告 | 先结论（flag / 利用链），再分步推导；脚本可直接运行；每题一句考点总结 |

## 免责声明

本项目只包含提示词与 Agent 配置，不含任何攻击载荷、漏洞利用代码或目标信息。
使用者需自行确保其行为符合当地法律及靶场授权范围。作者不对任何滥用负责。

## License

[MIT](LICENSE) © 2026 [1225455808](https://github.com/1225455808)

可自由使用、修改、分发，保留版权声明即可。
