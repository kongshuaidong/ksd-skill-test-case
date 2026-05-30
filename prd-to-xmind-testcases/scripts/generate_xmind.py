#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
将测试用例 JSON 转换为 XMind 脑图文件（.xmind）。

用法:
    python generate_xmind.py input.json [output.xmind]

JSON 结构见 ../reference.md
"""

from __future__ import annotations

import json
import sys
import uuid
import zipfile
from pathlib import Path
from typing import Any


def _uid() -> str:
    return uuid.uuid4().hex[:16]


def _escape_xml(text: str) -> str:
    if text is None:
        return ""
    return (
        str(text)
        .replace("&", "&amp;")
        .replace("<", "&lt;")
        .replace(">", "&gt;")
        .replace('"', "&quot;")
        .replace("'", "&apos;")
    )


def _make_topic(title: str, children: list[dict] | None = None, notes: str | None = None) -> dict:
    topic: dict[str, Any] = {"id": _uid(), "title": title}
    if notes:
        topic["notes"] = {"plain": {"content": notes}}
    if children:
        topic["children"] = {"attached": children}
    return topic


def _case_to_topics(case: dict) -> dict:
    case_id = case.get("id", "")
    title = case.get("title", "未命名用例")
    priority = case.get("priority", "")
    label = f"{case_id} {title}".strip()
    if priority:
        label = f"{label} [{priority}]"

    children: list[dict] = []
    precondition = case.get("precondition", "").strip()
    if precondition:
        children.append(_make_topic(f"前置条件：{precondition}"))

    steps = case.get("steps", [])
    if isinstance(steps, str):
        steps = [s.strip() for s in steps.split("\n") if s.strip()]
    for i, step in enumerate(steps, 1):
        step_text = step.lstrip("0123456789. ").strip()
        children.append(_make_topic(f"步骤{i}：{step_text}"))

    expected = case.get("expected", "").strip()
    if expected:
        children.append(_make_topic(f"预期：{expected}"))

    return _make_topic(label, children)


def json_to_xmind_structure(data: dict) -> dict:
    """将测试用例 JSON 转为 XMind content.json 中的 sheet 结构。"""
    root_title = data.get("title", "测试用例")
    if not root_title.endswith("测试用例"):
        root_title = f"{root_title} 测试用例"

    root_children: list[dict] = []

    for category in data.get("categories", []):
        cat_name = category.get("name", "未分类")
        cat_children: list[dict] = []

        for module in category.get("modules", []):
            mod_name = module.get("name", "默认模块")
            case_topics = [_case_to_topics(c) for c in module.get("cases", [])]
            if case_topics:
                cat_children.append(_make_topic(mod_name, case_topics))

        if cat_children:
            root_children.append(_make_topic(cat_name, cat_children))

    pending = data.get("pending_questions", [])
    if pending:
        q_topics = [
            _make_topic(f"{q.get('id', 'Q')}: {q.get('question', '')}")
            for q in pending
        ]
        root_children.append(_make_topic("待确认项", q_topics))

    return {
        "id": _uid(),
        "title": "Sheet 1",
        "rootTopic": _make_topic(root_title, root_children),
    }


def _generate_content_xml(sheet: dict) -> str:
    sheet_id = sheet.get("id", "sheet")
    sheet_title = sheet.get("title", "Sheet 1")
    root = sheet.get("rootTopic", {})

    def render_topics(topics: list[dict]) -> list[str]:
        parts: list[str] = []
        for t in topics:
            tid = t.get("id", _uid())
            title = t.get("title", "")
            attached = t.get("children", {}).get("attached", [])
            parts.append(f'      <topic id="{tid}">')
            parts.append(f"        <title>{_escape_xml(title)}</title>")
            if attached:
                parts.append("        <children>")
                parts.append('          <topics type="attached">')
                parts.extend(render_topics(attached))
                parts.append("          </topics>")
                parts.append("        </children>")
            parts.append("      </topic>")
        return parts

    lines = [
        '<?xml version="1.0" encoding="UTF-8" standalone="no"?>',
        '<xmap-content xmlns="urn:xmind:xmap:xmlns:content:2.0">',
        "  <sheet id=\"{}\">".format(sheet_id),
        "    <topic id=\"{}\">".format(root.get("id", "root")),
        "      <title>{}</title>".format(_escape_xml(root.get("title", "Root"))),
    ]

    attached = root.get("children", {}).get("attached", [])
    if attached:
        lines.append("      <children>")
        lines.append('        <topics type="attached">')
        lines.extend(render_topics(attached))
        lines.append("        </topics>")
        lines.append("      </children>")

    lines.extend([
        "    </topic>",
        "    <title>{}</title>".format(_escape_xml(sheet_title)),
        "  </sheet>",
        "</xmap-content>",
    ])
    return "\n".join(lines)


def create_xmind_file(sheet: dict, output_path: Path) -> None:
    """打包为 .xmind（ZIP）文件，兼容 XMind Zen / 2020+。"""
    thumbnail = (
        b"\x89PNG\r\n\x1a\n\x00\x00\x00\rIHDR\x00\x00\x00\x01"
        b"\x00\x00\x00\x01\x08\x02\x00\x00\x00\x90wS\xde"
        b"\x00\x00\x00\x0cIDATx\x9cc\xf8\x0f\x00\x00\x01\x01"
        b"\x00\x05\x18\xd4c\x00\x00\x00\x00IEND\xaeB`\x82"
    )
    metadata = {
        "dataStructureVersion": "2",
        "layoutEngineVersion": "3",
        "creator": {"name": "prd-to-xmind-testcases", "version": "1.0"},
    }
    manifest = {
        "file-entries": {
            "content.json": {},
            "content.xml": {},
            "metadata.json": {},
            "Thumbnails/thumbnail.png": {},
        }
    }

    output_path.parent.mkdir(parents=True, exist_ok=True)
    with zipfile.ZipFile(output_path, "w", zipfile.ZIP_DEFLATED) as zf:
        zf.writestr(
            "content.json",
            json.dumps([sheet], ensure_ascii=False, indent=2),
        )
        zf.writestr("content.xml", _generate_content_xml(sheet))
        zf.writestr("metadata.json", json.dumps(metadata, ensure_ascii=False))
        zf.writestr("manifest.json", json.dumps(manifest, ensure_ascii=False))
        zf.writestr("Thumbnails/", b"")
        zf.writestr("Thumbnails/thumbnail.png", thumbnail)


def load_testcases(path: Path) -> dict:
    with path.open(encoding="utf-8") as f:
        data = json.load(f)
    if "categories" not in data:
        raise ValueError("JSON 缺少 categories 字段，请参考 reference.md")
    return data


def main() -> int:
    if len(sys.argv) < 2:
        print("用法: python generate_xmind.py <input.json> [output.xmind]", file=sys.stderr)
        return 1

    input_path = Path(sys.argv[1])
    if not input_path.exists():
        print(f"错误: 找不到输入文件 {input_path}", file=sys.stderr)
        return 1

    output_path = (
        Path(sys.argv[2])
        if len(sys.argv) > 2
        else input_path.with_suffix(".xmind")
    )

    try:
        data = load_testcases(input_path)
        sheet = json_to_xmind_structure(data)
        create_xmind_file(sheet, output_path)
    except (json.JSONDecodeError, ValueError) as e:
        print(f"错误: {e}", file=sys.stderr)
        return 1

    total = sum(
        len(m.get("cases", []))
        for c in data.get("categories", [])
        for m in c.get("modules", [])
    )
    print(f"已生成: {output_path}")
    print(f"用例总数: {total}")
    return 0


if __name__ == "__main__":
    sys.exit(main())
