#!/usr/bin/env python3
"""生成智能体安全产品解决方案架构图 PNG。"""
# Copyright: zhengcandan

from __future__ import annotations

import argparse
import json
import math
import textwrap
from pathlib import Path

from PIL import Image, ImageDraw, ImageFont


DEFAULT_FONT = Path(r"C:\Windows\Fonts\msyh.ttc")
DEFAULT_BOLD_FONT = Path(r"C:\Windows\Fonts\msyhbd.ttc")

PALETTES = {
    "blue": {
        "title": "#0B2545",
        "subtitle": "#52616F",
        "line": "#D8DEE8",
        "layer": "#DCEBFA",
        "layer_border": "#8EB6DD",
        "node": "#FFFFFF",
        "node_alt": "#F4F6F9",
        "node_border": "#B9C6D3",
        "arrow": "#52616F",
        "text": "#1F2A37",
    },
    "green": {
        "title": "#123524",
        "subtitle": "#52615A",
        "line": "#D9E5DE",
        "layer": "#E1F2E8",
        "layer_border": "#8DBA9D",
        "node": "#FFFFFF",
        "node_alt": "#F5F8F6",
        "node_border": "#B9CDBF",
        "arrow": "#52615A",
        "text": "#1F2A37",
    },
    "gray": {
        "title": "#1F2937",
        "subtitle": "#667085",
        "line": "#D0D5DD",
        "layer": "#EAECF0",
        "layer_border": "#98A2B3",
        "node": "#FFFFFF",
        "node_alt": "#F9FAFB",
        "node_border": "#D0D5DD",
        "arrow": "#667085",
        "text": "#1F2937",
    },
}


TEMPLATES = {
    "situational-awareness": {
        "title": "态势感知智能体总体架构",
        "subtitle": "日志采集、态势分析、智能研判与联动处置",
        "layers": [
            {"name": "数据源与安全工具", "nodes": ["网络设备日志", "安全设备告警", "主机与终端日志", "应用与业务日志", "身份与账号日志", "云平台日志", "资产/漏洞/情报"]},
            {"name": "采集接入层", "nodes": ["Syslog 接入", "Agent 采集", "API 拉取", "消息队列", "文件/数据库采集"]},
            {"name": "日志治理与数据底座", "nodes": ["日志解析", "字段标准化", "时间归一", "资产账号映射", "质量检测", "脱敏与索引"]},
            {"name": "态势感知分析层", "nodes": ["规则检测", "异常行为分析", "关联分析", "攻击链分析", "风险评分", "威胁情报匹配"]},
            {"name": "智能体编排与工具层", "nodes": ["日志分析智能体", "告警研判智能体", "情报智能体", "处置智能体", "报告生成智能体", "工具调用网关"]},
            {"name": "运营与处置输出", "nodes": ["研判结论", "处置建议", "审批流", "工单流转", "SOAR 联动", "审计留痕", "复盘入库"]},
        ],
    },
    "agent-security": {
        "title": "智能体安全产品总体架构",
        "subtitle": "知识、模型、工具、流程与治理一体化",
        "layers": [
            {"name": "用户与入口", "nodes": ["安全运营人员", "管理人员", "业务人员", "Web 门户", "企业 IM", "API 入口"]},
            {"name": "智能体应用层", "nodes": ["知识问答智能体", "告警研判智能体", "情报分析智能体", "漏洞处置智能体", "合规报告智能体", "应急响应智能体"]},
            {"name": "编排与控制层", "nodes": ["意图识别", "任务规划", "多智能体协同", "提示词模板", "上下文管理", "流程编排"]},
            {"name": "模型与知识层", "nodes": ["大语言模型", "嵌入模型", "向量知识库", "文档知识库", "安全知识图谱", "评测集"]},
            {"name": "工具与系统集成", "nodes": ["SIEM", "SOAR", "EDR/XDR", "NDR/WAF", "CMDB", "工单系统", "威胁情报"]},
            {"name": "安全治理层", "nodes": ["身份认证", "权限控制", "数据脱敏", "工具白名单", "人工审批", "审计留痕", "效果评估"]},
        ],
    },
}


FLOW_TEMPLATES = {
    "data-flow": {
        "title": "态势感知智能体数据与任务流",
        "subtitle": "从日志采集到复盘优化的安全运营链路",
        "steps": [
            "日志/告警/资产情报",
            "采集接入",
            "解析清洗与标准化",
            "资产账号映射",
            "数据湖与索引检索",
            "规则检测与关联分析",
            "告警与风险事件",
            "智能体任务规划",
            "工具调用与证据补充",
            "研判结论与处置建议",
            "审批/工单/SOAR",
            "复盘入库与优化",
        ],
        "loop_to": 7,
    },
    "response-loop": {
        "title": "联动处置闭环流程",
        "subtitle": "告警研判、风险分级、人工审批、执行回写与复盘",
        "steps": [
            "告警或事件线索",
            "智能体研判",
            "动作风险分级",
            "低风险自动补充",
            "中风险生成策略草案",
            "高风险人工审批",
            "调用 SOAR 或安全工具",
            "回写处置结果",
            "审计留痕与复盘优化",
        ],
        "loop_to": None,
    },
    "governance-loop": {
        "title": "智能体安全治理闭环",
        "subtitle": "权限、数据、工具、审批、审计与评估的持续治理",
        "steps": [
            "身份认证",
            "角色授权",
            "数据脱敏",
            "知识权限隔离",
            "工具白名单",
            "高风险审批",
            "审计留痕",
            "效果评估",
            "持续优化",
        ],
        "loop_to": 0,
    },
}


def load_font(size: int, bold: bool = False):
    path = DEFAULT_BOLD_FONT if bold and DEFAULT_BOLD_FONT.exists() else DEFAULT_FONT
    if path.exists():
        return ImageFont.truetype(str(path), size)
    return ImageFont.load_default()


def text_width(draw: ImageDraw.ImageDraw, text: str, font) -> int:
    return int(draw.textlength(text, font=font))


def wrap_text(draw: ImageDraw.ImageDraw, text: str, font, max_width: int) -> list[str]:
    if text_width(draw, text, font) <= max_width:
        return [text]
    lines: list[str] = []
    current = ""
    for ch in text:
        trial = current + ch
        if text_width(draw, trial, font) <= max_width:
            current = trial
        else:
            if current:
                lines.append(current)
            current = ch
    if current:
        lines.append(current)
    return lines


def draw_centered_text(draw, box, text, font, fill, max_lines=3):
    x1, y1, x2, y2 = box
    lines = wrap_text(draw, text, font, max(10, x2 - x1 - 26))[:max_lines]
    line_height = font.size + 7
    total_height = len(lines) * line_height
    y = y1 + ((y2 - y1) - total_height) / 2
    for line in lines:
        x = x1 + ((x2 - x1) - text_width(draw, line, font)) / 2
        draw.text((x, y), line, font=font, fill=fill)
        y += line_height


def draw_round_box(draw, box, text, fill, outline, text_fill, radius, font):
    draw.rounded_rectangle(box, radius=radius, fill=fill, outline=outline, width=2)
    draw_centered_text(draw, box, text, font, text_fill)


def draw_arrow(draw, start, end, fill, width=3):
    draw.line([start, end], fill=fill, width=width)
    sx, sy = start
    ex, ey = end
    if abs(ex - sx) >= abs(ey - sy):
        sign = 1 if ex >= sx else -1
        points = [(ex, ey), (ex - sign * 15, ey - 8), (ex - sign * 15, ey + 8)]
    else:
        sign = 1 if ey >= sy else -1
        points = [(ex, ey), (ex - 8, ey - sign * 15), (ex + 8, ey - sign * 15)]
    draw.polygon(points, fill=fill)


def normalize_spec(args) -> dict:
    if args.input:
        data = json.loads(Path(args.input).read_text(encoding="utf-8"))
    else:
        data = {**TEMPLATES, **FLOW_TEMPLATES}[args.template].copy()
    data.setdefault("title", args.title or data.get("title") or "智能体安全产品架构图")
    if args.title:
        data["title"] = args.title
    if args.subtitle:
        data["subtitle"] = args.subtitle
    data.setdefault("subtitle", "")
    return data


def render_layered(spec: dict, output: Path, palette_name: str = "blue", width: int = 1800):
    palette = PALETTES.get(palette_name, PALETTES["blue"])
    layers = spec.get("layers", [])
    if not layers:
        raise ValueError("架构图缺少 layers 数据。")

    layer_height = 150
    layer_gap = 26
    top = 160
    bottom = 80
    height = top + len(layers) * layer_height + (len(layers) - 1) * layer_gap + bottom
    image = Image.new("RGB", (width, height), "#FFFFFF")
    draw = ImageDraw.Draw(image)

    title_font = load_font(38, True)
    subtitle_font = load_font(22, False)
    layer_font = load_font(24, True)
    node_font = load_font(20, False)

    draw.text((70, 42), spec["title"], fill=palette["title"], font=title_font)
    if spec.get("subtitle"):
        draw.text((72, 92), spec["subtitle"], fill=palette["subtitle"], font=subtitle_font)
    draw.line((70, 125, width - 70, 125), fill=palette["line"], width=3)

    label_x1, label_x2 = 70, 300
    body_x1, body_x2 = 360, width - 80
    for index, layer in enumerate(layers):
        y1 = top + index * (layer_height + layer_gap)
        y2 = y1 + layer_height
        draw_round_box(
            draw,
            (label_x1, y1, label_x2, y2),
            layer["name"],
            palette["layer"],
            palette["layer_border"],
            palette["title"],
            14,
            layer_font,
        )
        draw.rounded_rectangle(
            (body_x1, y1, body_x2, y2),
            radius=16,
            fill="#F8FBFE" if index % 2 == 0 else palette["node_alt"],
            outline=palette["node_border"],
            width=2,
        )

        nodes = layer.get("nodes", [])
        columns = max(1, min(len(nodes), 7))
        cell_width = (body_x2 - body_x1 - 34) / columns
        for node_index, node in enumerate(nodes):
            row = node_index // columns
            col = node_index % columns
            rows = math.ceil(len(nodes) / columns)
            available_height = layer_height - 50
            node_height = min(78, max(54, (available_height - (rows - 1) * 12) / rows))
            x1 = int(body_x1 + 17 + col * cell_width)
            x2 = int(x1 + cell_width - 14)
            y_node1 = int(y1 + 25 + row * (node_height + 12))
            y_node2 = int(y_node1 + node_height)
            draw_round_box(
                draw,
                (x1, y_node1, x2, y_node2),
                str(node),
                palette["node"],
                palette["node_border"],
                palette["text"],
                10,
                node_font,
            )

        if index < len(layers) - 1:
            x = (body_x1 + body_x2) // 2
            draw_arrow(draw, (x, y2 + 5), (x, y2 + layer_gap - 7), palette["arrow"])

    output.parent.mkdir(parents=True, exist_ok=True)
    image.save(output)


def render_flow(spec: dict, output: Path, palette_name: str = "blue", width: int = 1800):
    palette = PALETTES.get(palette_name, PALETTES["blue"])
    steps = spec.get("steps", [])
    if not steps:
        raise ValueError("流程图缺少 steps 数据。")

    columns = 4
    box_width = 350
    box_height = 92
    x_gap = 80
    y_gap = 105
    left = 95
    top = 155
    rows = math.ceil(len(steps) / columns)
    height = top + rows * box_height + (rows - 1) * y_gap + 95

    image = Image.new("RGB", (width, height), "#FFFFFF")
    draw = ImageDraw.Draw(image)
    title_font = load_font(36, True)
    subtitle_font = load_font(21, False)
    node_font = load_font(21, True)

    draw.text((70, 42), spec.get("title", "流程图"), fill=palette["title"], font=title_font)
    if spec.get("subtitle"):
        draw.text((72, 90), spec["subtitle"], fill=palette["subtitle"], font=subtitle_font)
    draw.line((70, 124, width - 70, 124), fill=palette["line"], width=3)

    centers = []
    for index, step in enumerate(steps):
        row, col = divmod(index, columns)
        x1 = left + col * (box_width + x_gap)
        y1 = top + row * (box_height + y_gap)
        x2 = x1 + box_width
        y2 = y1 + box_height
        fill = palette["node"] if index % 2 == 0 else palette["node_alt"]
        draw_round_box(
            draw,
            (x1, y1, x2, y2),
            f"{index + 1}. {step}",
            fill,
            palette["node_border"],
            palette["text"],
            14,
            node_font,
        )
        centers.append((x1, y1, x2, y2, (x1 + x2) // 2, (y1 + y2) // 2))

    for index in range(len(centers) - 1):
        x1, y1, x2, y2, cx, cy = centers[index]
        nx1, ny1, nx2, ny2, ncx, ncy = centers[index + 1]
        if y1 == ny1:
            draw_arrow(draw, (x2 + 6, cy), (nx1 - 8, ncy), palette["arrow"])
        else:
            draw_arrow(draw, (cx, y2 + 6), (ncx, ny1 - 8), palette["arrow"])

    loop_to = spec.get("loop_to")
    if loop_to is not None and 0 <= int(loop_to) < len(centers):
        sx1, sy1, sx2, sy2, scx, scy = centers[-1]
        tx1, ty1, tx2, ty2, tcx, tcy = centers[int(loop_to)]
        y = max(sy2, ty2) + 40
        draw.line([(scx, sy2 + 8), (scx, y), (tcx, y), (tcx, ty2 + 8)], fill=palette["arrow"], width=3)
        draw_arrow(draw, (tcx, ty2 + 35), (tcx, ty2 + 8), palette["arrow"])

    output.parent.mkdir(parents=True, exist_ok=True)
    image.save(output)


def write_sample_json(path: Path):
    spec = {
        "title": "自定义智能体安全架构图",
        "subtitle": "可按客户项目修改层级和节点",
        "layers": [
            {"name": "用户入口", "nodes": ["安全运营人员", "管理人员", "业务系统入口"]},
            {"name": "智能体应用", "nodes": ["知识问答", "告警研判", "处置建议", "报告生成"]},
            {"name": "平台能力", "nodes": ["模型服务", "知识库", "工具网关", "审批服务", "审计服务"]},
            {"name": "对接系统", "nodes": ["SIEM", "SOAR", "EDR", "CMDB", "工单系统"]},
        ],
    }
    path.write_text(json.dumps(spec, ensure_ascii=False, indent=2), encoding="utf-8")


def main():
    parser = argparse.ArgumentParser(description="生成智能体安全产品解决方案架构图 PNG。")
    parser.add_argument("-i", "--input", help="自定义架构 JSON 文件路径。")
    parser.add_argument("-o", "--output", default="architecture-diagram.png", help="输出 PNG 路径。")
    parser.add_argument("--template", choices=sorted({**TEMPLATES, **FLOW_TEMPLATES}), default="situational-awareness", help="内置模板名称。")
    parser.add_argument("--kind", choices=["auto", "layered", "flow"], default="auto", help="图类型，默认根据模板自动判断。")
    parser.add_argument("--title", help="覆盖图标题。")
    parser.add_argument("--subtitle", help="覆盖图副标题。")
    parser.add_argument("--palette", choices=sorted(PALETTES), default="blue", help="配色方案。")
    parser.add_argument("--width", type=int, default=1800, help="图片宽度，默认 1800。")
    parser.add_argument("--write-sample-json", help="输出一份自定义 JSON 示例后退出。")
    args = parser.parse_args()

    if args.write_sample_json:
        write_sample_json(Path(args.write_sample_json))
        print(f"示例 JSON 已生成：{args.write_sample_json}")
        return

    spec = normalize_spec(args)
    output = Path(args.output)
    kind = args.kind
    if kind == "auto":
        kind = "flow" if "steps" in spec else "layered"
    if kind == "flow":
        render_flow(spec, output, palette_name=args.palette, width=args.width)
        print(f"流程图已生成：{output}")
    else:
        render_layered(spec, output, palette_name=args.palette, width=args.width)
        print(f"架构图已生成：{output}")


if __name__ == "__main__":
    main()
