#!/usr/bin/env python3
"""Import a reviewed Blender Skills revision as internal playbooks, without running its installer."""

from pathlib import Path
import argparse
import hashlib
import json
import re
import subprocess
import sys

sys.dont_write_bytecode = True
ROOT = Path(__file__).resolve().parents[1] / "swarm-cursor"
sys.path.insert(0, str(ROOT / "scripts"))
from blender_routes import topics, guide

PIN = "7867ac6d76b274f6b7fce65d53d996e4aed3ef2c"
URL = "https://github.com/arjun988/blender-skills"


def source(repo):
    def git(*args):
        return subprocess.check_output(["git", "-C", str(repo), *args])

    if git("rev-parse", "HEAD").decode().strip() != PIN:
        raise ValueError("Use the reviewed commit " + PIN)
    # Only track the canonical copy. The Cursor tree mirrors this content.
    version = json.loads(git("show", PIN + ":version.json"))
    originals = {f.split("/", 2)[-1]: buf for f, buf in git_documents(git)}
    guides = {Path(k).parent.name for k in originals if k.endswith("/SKILL.md")}
    if len(guides) != version["skills"] or len(originals) - len(guides) != version["references"]:
        raise ValueError("Upstream counts changed")
    if guides != set(topics()) - {"reference-image-match"}:
        raise ValueError("Update Chinese routes before importing a new pack")
    return originals, git("show", PIN + ":LICENSE"), version


def git_documents(git):
    prefix = ".claude/skills/"
    raw = git("ls-tree", "-r", "--name-only", PIN, "--", prefix)
    for f in raw.decode().splitlines():
        if not re.fullmatch(r"\.claude/skills/[a-zA-Z0-9_./-]+\.md", f) or ".." in f:
            raise ValueError("Unexpected upstream asset: " + f)
        yield f, git("show", PIN + ":" + f)


def adapt(name, body):
    if name.endswith("/SKILL.md"):
        meta, body = body.removeprefix("---\n").split("\n---\n", 1)
        if "name: " + name.split("/")[0] + "\n" not in meta:
            raise ValueError(name)
        desc = next(x.split(": ", 1)[1] for x in meta.splitlines() if x.startswith("description: "))
        body = "> " + desc + "\n\n" + body.lstrip()
    body = body.replace("/SKILL.md", "/guide.md")
    if name == "references/mcp-integration.md":
        body = re.sub(
            r"^\*\*Setup:.*$",
            "**Setup** — [Workshop connection and capability checks](../../blender-bridge.md).",
            body,
            flags=re.M,
        )
    if name == "references/reference-image-match.md":
        for f in ["realistic-style/references/pbr-values.md", "materials/references/surface-recipes.md"]:
            body = body.replace("‘" + f + "’", "‘../" + f + "’").replace(
                chr(96) + f + chr(96), chr(96) + "../" + f + chr(96)
            )
    if name == "godot-export/SKILL.md":
        body = body.replace("naming-conventions.md", "../references/naming-conventions.md")
    return re.sub(r"(?m)^(\d+\.)[ \t]+$", r"\1", body.rstrip()) + "\n"


def import_pack(repo, dest):
    if dest.exists():
        raise FileExistsError(
            "Choose a fresh destination. Review differences before replacing a previous pack."
        )
    docs, license_text, version = source(repo)
    dest.mkdir(parents=True)
    (dest / "LICENSE").write_bytes(license_text)
    data = {
        "repository": URL,
        "commit": PIN,
        "version": version["version"],
        "guides": version["skills"],
        "references": version["references"],
        "documents": {},
    }
    for key, raw in sorted(docs.items()):
        entry = key.replace("/SKILL.md", "/guide.md")
        item = dest / entry
        item.parent.mkdir(parents=True, exist_ok=True)
        result = adapt(key, raw.decode()).encode()
        item.write_bytes(result)
        data["documents"][entry] = hashlib.sha256(result).hexdigest()
    (dest / "manifest.json").write_text(
        json.dumps(data, ensure_ascii=False, indent=2) + "\n", encoding="utf8"
    )
    lines = [
        "# Blender 专项索引",
        "",
        "下表是同一个技能内部的资料。先按任务查其中两三份，缺什么再补。参考图对齐是共享流程，单列方便检索。",
        "",
        "改编自 [arjun988/blender-skills v"
        + data["version"]
        + "]("
        + URL
        + "/tree/"
        + PIN
        + ") 的 95 个专项和 176 份参考资料，保留 [MIT 许可](LICENSE)。导入时合并两套镜像中的一份，移除重复入口元数据，按内部文件名修复链接。参见[版本清单](manifest.json)。",
        "",
        "各专项提供制作建议，不授予软件、终端、外部服务或文件权限。涉及 MCP、外部素材、现有工程和交付范围时，以[连接与执行](../blender-bridge.md)及当前任务为准。文中 activate 或 delegate 指查阅本地专项，不需要安装更多技能或启动其他智能体。",
    ]
    now = None
    for key, (group, title, signals) in topics().items():
        if group != now:
            lines += ["", "## " + group, "", "| 专项 | 典型输入 |", "| --- | --- |"]
            now = group
        link = guide(key).split("blender/", 1)[1]
        lines += ["| [" + title + "](" + link + ") | " + "、".join(signals[:7]) + " |"]
    lines += ["", "## 共享资料", ""]
    for p in sorted((dest / "references").glob("*.md")):
        lines.append("- [" + p.stem + "](references/" + p.name + ")")
    (dest / "index.md").write_text("\n".join(lines) + "\n", encoding="utf8")
    print(f"Imported {version['skills']} playbooks and {version['references']} references.")


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("source", type=Path)
    parser.add_argument("--out", type=Path, required=True)
    opts = parser.parse_args()
    import_pack(opts.source, opts.out)
