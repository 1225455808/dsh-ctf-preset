# CHANGELOG

## 1.1.0 — Web 专精重写

**定位收窄**：从「Web / Pwn / Rev / Crypto / Misc 全能」改为**只打 Web**。

**环境事实修正（最重要）**：原版要求所有命令走 WSL2，但实测 WSL 里没有 nuclei / php / java，
而 `D:\CTF-Web\bin` 已在 PATH 上，全套 Web 工具可用。现改为以 Windows + `D:\CTF-Web` 为主，
WSL 仅作备用；并写死 java8 路径（ysoserial / shiro 用默认 Java 17 会失败）。

**方法论升级**（依据 T3MP3ST / EnIGMA / Muteki 的公开结论）：

- 新增 **RECON 阶段**：侦察未完成不得提漏洞假设，必须产出 STACK / SURFACE / BUG-HYP / WHY。
- 新增 **反隧道三定律**：反代优先怀疑、版本钉死查 CVE、源码干净说明在配置或第三方库。
- 停机条件从「连续 3 次无进展」改为 **「同攻击类 3 次无进展先换类；连续 6 轮无新增事实才停机」**。
  原阈值与 T3MP3ST 观测到的「过早放弃」失败模式冲突。
- `facts` 现在**必须附证据**（命令 + 关键输出，或文件:行号），否则只能记 observation。
- 清除各方向的「菜谱式」清单，改为**攻击面分类 + 判定顺序**，避免预制答案封顶模型能力。

**工程细节**：

- `tool-result-pruner` 阈值 8192 → 6000（Web 大响应更多，更容易冲爆）。
- 工具纪律新增：`curl.exe` 而非 `curl` 别名、跨层调用写脚本文件、大响应先落盘再 rg、下载先测速。
- 新增知识库指路：`D:\CTF-Web\README.md` 按章节号精读，禁止通读。

## 1.0.0 — 首版

全方向 CTF 预设：persona + 工具组 + compaction。
