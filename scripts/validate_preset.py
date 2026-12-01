#!/usr/bin/env python3
"""校验 cordis.patch.yml 的结构与 package.json 的清单字段。

只做静态检查，不启动 DSH。CI 与本地都能跑：
    python scripts/validate_preset.py
"""

from __future__ import annotations

import json
import sys
from pathlib import Path

try:
    import yaml
except ImportError:  # pragma: no cover
    sys.exit("需要 PyYAML：pip install pyyaml")

ROOT = Path(__file__).resolve().parent.parent
PATCH = ROOT / "cordis.patch.yml"
PKG = ROOT / "package.json"

REQUIRED_TEMPLATE_KEYS = {"id", "plugins"}
REQUIRED_PKG_KEYS = {"name", "version", "license", "dsh"}

errors: list[str] = []


class Loader(yaml.SafeLoader):
    """允许 DSH 的 !!js 标签，把它当成不透明字符串。"""


Loader.add_constructor("tag:yaml.org,2002:js", lambda loader, node: "<js>")
Loader.add_multi_constructor("!", lambda loader, suffix, node: f"<{suffix}>")


def check(cond: bool, msg: str) -> None:
    if not cond:
        errors.append(msg)


def validate_patch() -> dict:
    raw = PATCH.read_text(encoding="utf-8")
    doc = yaml.load(raw, Loader=Loader)

    check(isinstance(doc, list) and len(doc) == 1, "顶层必须是只含一个条目的列表")
    if not isinstance(doc, list) or not doc:
        return {}
    check("insert" in doc[0], "顶层条目必须是 insert")
    rows = doc[0].get("insert") or []
    check(len(rows) == 1, f"insert 下应只有一个预设声明，实际 {len(rows)} 个")
    if not rows:
        return {}

    row = rows[0]
    check(row.get("name") == "@deepseek-ai/dsh-agent-preset", "预设行的 name 必须是 @deepseek-ai/dsh-agent-preset")
    check(str(row.get("id", "")).startswith("preset-"), "预设行的 Loader id 应为 preset-<id>")

    cfg = row.get("config")
    check(isinstance(cfg, dict), "config 必须是一个对象")
    if not isinstance(cfg, dict):
        return row

    missing = REQUIRED_TEMPLATE_KEYS - set(cfg)
    check(not missing, f"config 缺少字段: {sorted(missing)}")
    check(
        isinstance(cfg.get("id"), str) and cfg["id"].replace("-", "").islower(),
        "config.id 只能是小写字母/数字/连字符",
    )

    plugins = cfg.get("plugins") or []
    check(isinstance(plugins, list) and len(plugins) > 0, "config.plugins 不能为空")
    ids = [p.get("id") for p in plugins if isinstance(p, dict)]
    check(len(ids) == len(set(ids)), f"plugins 存在重复 id: {sorted({i for i in ids if ids.count(i) > 1})}")
    for p in plugins:
        if not isinstance(p, dict):
            errors.append("plugins 里存在非对象条目")
            continue
        check("id" in p and "name" in p, f"插件行缺少 id 或 name: {p.get('id')}")

    persona = next((p for p in plugins if p.get("id") == "persona"), None)
    check(persona is not None, "必须挂载 persona")
    if persona:
        prefix = (persona.get("config") or {}).get("prefix") or ""
        check(len(prefix) > 500, "persona.prefix 过短，可能没写")

    return row


def validate_pkg() -> None:
    pkg = json.loads(PKG.read_text(encoding="utf-8"))
    missing = REQUIRED_PKG_KEYS - set(pkg)
    check(not missing, f"package.json 缺少字段: {sorted(missing)}")
    dsh = pkg.get("dsh") or {}
    patch = ((dsh.get("bundle") or {}).get("patch"))
    check(isinstance(patch, str) and patch.startswith("./"), "dsh.bundle.patch 必须是相对路径")
    if isinstance(patch, str):
        target = ROOT / (patch[2:] if patch.startswith("./") else patch)
        check(target.exists(), f"dsh.bundle.patch 指向的文件不存在: {patch}")
    check("engines" in pkg, "package.json 建议声明 engines.dsh")
    check("license" in pkg, "package.json 必须声明 license")


def main() -> int:
    validate_patch()
    validate_pkg()

    if errors:
        print(f"校验失败，{len(errors)} 个问题：")
        for e in errors:
            print("  -", e)
        return 1

    print("校验通过：cordis.patch.yml 结构与 package.json 清单均正常")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
