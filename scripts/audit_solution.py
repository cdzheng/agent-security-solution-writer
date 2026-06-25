#!/usr/bin/env python3
"""Audit an agent security solution draft and generate a Markdown report."""
# Copyright: zhengcandan

from __future__ import annotations

import argparse
import re
import sys
from dataclasses import dataclass
from pathlib import Path


@dataclass(frozen=True)
class CheckItem:
    name: str
    keywords: tuple[str, ...]
    description: str
    weight: int = 1


@dataclass
class CheckResult:
    area: str
    status: str
    finding: str
    fix: str


REQUIRED_SECTIONS = [
    CheckItem("项目背景", ("项目背景", "建设背景", "背景"), "说明为什么需要智能体安全能力。"),
    CheckItem("客户现状与挑战", ("客户现状", "现状与挑战", "痛点", "挑战"), "结合客户行业、系统和运营模式说明问题。"),
    CheckItem("建设目标", ("建设目标", "项目目标", "目标"), "说明可落地、可衡量的建设目标。"),
    CheckItem("总体设计原则", ("设计原则", "总体原则", "建设原则"), "体现安全可控、可集成、人机协同和可度量。"),
    CheckItem("总体架构", ("总体架构", "系统架构", "平台架构", "技术架构"), "说明分层架构和各层职责。", 2),
    CheckItem("核心能力设计", ("核心能力", "能力设计", "产品能力"), "覆盖知识、规划、工具调用、流程、审计、评估和权限。", 2),
    CheckItem("典型应用场景", ("典型应用场景", "应用场景", "业务场景", "场景设计"), "场景需要包含输入、流程、输出、审批点和价值。", 2),
    CheckItem("集成方案", ("集成方案", "系统集成", "对接方案", "接口集成"), "说明系统、数据、身份、权限和输出通道。"),
    CheckItem("安全与治理设计", ("安全与治理", "安全治理", "治理设计", "安全控制"), "单独说明权限、审批、审计、脱敏、注入防护和兜底。", 2),
    CheckItem("部署方案", ("部署方案", "部署架构", "部署模式"), "说明模型、知识库、网络、访问路径和数据边界。"),
    CheckItem("实施路径", ("实施路径", "实施计划", "实施阶段", "建设路径"), "分阶段说明交付物和验收重点。"),
    CheckItem("运营与持续优化", ("运营", "持续优化", "运维", "优化机制"), "说明知识、提示词、流程、评估和反馈优化。"),
    CheckItem("预期收益与指标", ("预期收益", "收益", "评估指标", "度量指标"), "收益要有机制和可衡量指标。"),
    CheckItem("风险与保障措施", ("风险", "保障措施", "风险控制", "应对措施"), "列出真实风险并对应控制措施。"),
    CheckItem("范围与假设", ("范围说明", "配置", "假设", "边界"), "说明模块、集成、用户、部署和未确认假设。"),
]

AGENT_SECURITY_CONTROLS = [
    CheckItem("使用者与角色", ("角色", "用户", "使用者", "RBAC", "权限"), "说明谁可以使用每个智能体。"),
    CheckItem("数据访问边界", ("数据访问", "数据边界", "知识库权限", "数据隔离"), "说明智能体可访问哪些数据。"),
    CheckItem("工具调用边界", ("工具调用", "工具白名单", "API 调用", "插件"), "说明智能体可调用哪些工具。"),
    CheckItem("人工审批", ("人工审批", "人工确认", "人机协同", "人工复核"), "高风险动作需要人工审批。"),
    CheckItem("审计留痕", ("审计", "日志", "留痕", "追溯"), "记录输入、输出、工具调用和操作结果。"),
    CheckItem("证据来源", ("证据", "来源", "引用", "可追溯"), "输出建议需要关联证据来源。"),
    CheckItem("幻觉评估", ("幻觉", "无依据", "评估", "准确率"), "说明如何评估幻觉和不安全输出。"),
    CheckItem("提示词注入防护", ("提示词注入", "Prompt Injection", "恶意指令", "指令防护"), "说明提示词注入和恶意指令防护。"),
    CheckItem("人工兜底", ("人工兜底", "人工接管", "失败回退", "紧急停止"), "不确定或高风险时需要人工兜底。"),
]

LAZY_PATTERNS = [
    ("泛化套话", ("赋能", "闭环", "全场景", "智能化升级", "生态融合", "全面提升"), "减少空泛宣传语，补充具体机制、场景和指标。"),
    ("空泛收益", ("提升效率", "降低成本", "提高质量", "增强能力"), "收益表述需要说明通过什么机制、在哪个流程、用什么指标衡量。"),
    ("绝对化承诺", ("零风险", "100%准确", "百分百准确", "完全替代", "彻底解决", "全自动闭环", "一键实现"), "删除绝对化承诺，改为辅助、降低、缩短、增强、持续优化等稳健表述。"),
]

SOURCE_HINTS = (
    "http://",
    "https://",
    "资料来源",
    "参考资料",
    "OWASP",
    "NIST",
    "MITRE",
    "CISA",
    "CNCERT",
    "CNVD",
    "CNNVD",
    "国家互联网信息办公室",
    "全国信息安全标准化技术委员会",
)


def configure_console() -> None:
    for stream in (sys.stdout, sys.stderr):
        try:
            stream.reconfigure(encoding="utf-8")
        except AttributeError:
            pass


def read_text(path: Path) -> str:
    for encoding in ("utf-8-sig", "utf-8", "gb18030"):
        try:
            return path.read_text(encoding=encoding)
        except UnicodeDecodeError:
            continue
    raise UnicodeDecodeError("unknown", b"", 0, 1, f"无法识别文件编码：{path}")


def normalize(text: str) -> str:
    return re.sub(r"\s+", " ", text)


def count_hits(text: str, keywords: tuple[str, ...]) -> int:
    return sum(text.lower().count(keyword.lower()) for keyword in keywords)


def evaluate_items(text: str, items: list[CheckItem], category: str) -> tuple[list[CheckResult], int, int]:
    results: list[CheckResult] = []
    score = 0
    max_score = sum(item.weight * 2 for item in items)

    for item in items:
        hits = count_hits(text, item.keywords)
        if hits >= 2:
            status = "通过"
            finding = f"已覆盖：{item.description}"
            fix = "保持现有内容，并确认是否结合客户实际。"
            score += item.weight * 2
        elif hits == 1:
            status = "部分通过"
            finding = f"有提及但可能不充分：{item.description}"
            fix = f"补充“{item.name}”相关内容，至少说明背景、机制、落地方式和输出结果。"
            score += item.weight
        else:
            status = "缺失"
            finding = f"未发现明显内容：{item.description}"
            fix = f"新增“{item.name}”章节或段落。"

        results.append(CheckResult(f"{category} - {item.name}", status, finding, fix))

    return results, score, max_score


def evaluate_sources(text: str) -> CheckResult:
    hits = count_hits(text, SOURCE_HINTS)
    if hits >= 3:
        return CheckResult("权威来源", "通过", "发现多个来源或权威机构线索。", "确认引用是否确实支撑对应结论。")
    if hits >= 1:
        return CheckResult("权威来源", "部分通过", "发现少量来源线索，但可能不足以支撑背景、趋势或合规判断。", "补充官方监管、标准、漏洞平台或 OWASP/NIST/MITRE 等来源。")
    return CheckResult("权威来源", "缺失", "未发现 URL、资料来源或权威机构引用。", "补充参考资料、脚注或素材记录表，尤其是项目背景和安全治理章节。")


def evaluate_lazy_patterns(text: str) -> list[CheckResult]:
    results: list[CheckResult] = []
    for name, keywords, fix in LAZY_PATTERNS:
        hits = count_hits(text, keywords)
        if name == "空泛收益":
            if hits >= 8:
                status = "部分通过"
                finding = f"发现 {hits} 处常见收益表达，可能存在泛化。"
            else:
                status = "通过"
                finding = "未发现明显收益套话堆叠。"
        elif hits:
            status = "缺失" if name == "绝对化承诺" else "部分通过"
            finding = f"发现 {hits} 处疑似{name}表达。"
        else:
            status = "通过"
            finding = f"未发现明显{name}问题。"
        results.append(CheckResult(f"AI 偷懒检测 - {name}", status, finding, fix if status != "通过" else "无需处理。"))
    return results


def evaluate_depth(raw_text: str, compact_text: str) -> list[CheckResult]:
    results: list[CheckResult] = []
    chinese_chars = len(re.findall(r"[\u4e00-\u9fff]", raw_text))
    table_rows = len(re.findall(r"^\s*\|.+\|\s*$", raw_text, flags=re.MULTILINE))
    flow_markers = raw_text.count("->") + raw_text.count("→")
    mermaid_blocks = len(re.findall(r"```mermaid", raw_text, flags=re.IGNORECASE))
    diagram_hits = count_hits(compact_text, ("架构图", "流程图", "拓扑图", "数据流图", "处置闭环图", "Mermaid", "flowchart", "graph"))
    paragraphs = len([block for block in re.split(r"\n\s*\n", raw_text) if len(block.strip()) >= 80 and not block.lstrip().startswith("|")])
    input_output_hits = count_hits(compact_text, ("输入", "输出", "处理流程", "执行流程", "调用", "证据", "审批点"))
    integration_hits = count_hits(compact_text, ("集成", "对接", "API", "Webhook", "工单", "SOAR", "SIEM", "EDR", "日志平台"))
    metric_hits = count_hits(compact_text, ("指标", "耗时", "比例", "率", "时长", "采纳率", "接管率"))

    if chinese_chars >= 5000:
        results.append(CheckResult("方案深度 - 篇幅", "通过", f"正文中文字符约 {chinese_chars} 个，具备标准方案展开基础。", "保持章节深度，继续结合客户信息细化。"))
    elif chinese_chars >= 2500:
        results.append(CheckResult("方案深度 - 篇幅", "部分通过", f"正文中文字符约 {chinese_chars} 个，接近简版方案，可能不足以支撑正式售前交付。", "补充架构、能力、场景、集成、安全治理和实施细节。"))
    else:
        results.append(CheckResult("方案深度 - 篇幅", "缺失", f"正文中文字符约 {chinese_chars} 个，明显偏短。", "按深度方案要求扩展到至少 2500 到 4000 字，标准售前方案建议 5000 字以上。"))

    if paragraphs >= 20:
        results.append(CheckResult("方案深度 - 正文论述", "通过", f"发现 {paragraphs} 个较完整正文段落，文档式阐述较充分。", "保持正文论述，不要退化为表格堆砌。"))
    elif paragraphs >= 10:
        results.append(CheckResult("方案深度 - 正文论述", "部分通过", f"发现 {paragraphs} 个较完整正文段落，仍可能偏概要。", "补充建设背景、架构说明、能力设计、场景说明和集成边界的连续论述。"))
    else:
        results.append(CheckResult("方案深度 - 正文论述", "缺失", f"仅发现 {paragraphs} 个较完整正文段落，文档式阐述不足。", "减少表格堆砌，补充正式售前方案正文。"))

    if mermaid_blocks >= 2 or diagram_hits >= 6:
        results.append(CheckResult("方案深度 - 图示", "通过", f"发现 {mermaid_blocks} 个 Mermaid 图块、{diagram_hits} 个图示信号。", "确认至少包含总体架构图、数据流图或处置闭环图。"))
    elif mermaid_blocks >= 1 or diagram_hits >= 2:
        results.append(CheckResult("方案深度 - 图示", "部分通过", f"发现 {mermaid_blocks} 个 Mermaid 图块、{diagram_hits} 个图示信号。", "补充总体架构图，并在图后说明各层职责和调用关系。"))
    else:
        results.append(CheckResult("方案深度 - 图示", "缺失", "未发现明显架构图或流程图。", "完整方案必须补充总体架构图，建议使用 Mermaid。"))

    if table_rows >= 8:
        results.append(CheckResult("方案深度 - 表格", "通过", f"发现 {table_rows} 行 Markdown 表格，结构化表达较充分。", "确认表格内容不是空泛罗列。"))
    elif table_rows >= 2:
        results.append(CheckResult("方案深度 - 表格", "部分通过", f"发现 {table_rows} 行 Markdown 表格，结构化表达偏少。", "补充架构表、能力表、集成表、实施表或风险表。"))
    else:
        results.append(CheckResult("方案深度 - 表格", "缺失", "未发现明显 Markdown 表格。", "至少补充架构表、能力表、集成表、实施表和风险表中的 2 到 3 类。"))

    if flow_markers >= 10 and mermaid_blocks == 0:
        results.append(CheckResult("方案深度 - 流程表达", "部分通过", f"发现 {flow_markers} 个裸流程箭头，但未发现 Mermaid 图块。", "不要用 A -> B -> C 替代正式方案图示；改为 Mermaid 图或正式流程说明。"))
    elif mermaid_blocks >= 1 or diagram_hits >= 2:
        results.append(CheckResult("方案深度 - 流程表达", "通过", "发现正式图示或流程图信号。", "图后补充流程说明和关键控制点。"))
    elif flow_markers >= 2:
        results.append(CheckResult("方案深度 - 流程表达", "部分通过", f"发现 {flow_markers} 个流程箭头，但表达可能偏草稿化。", "补充正式流程说明或 Mermaid 图。"))
    else:
        results.append(CheckResult("方案深度 - 流程表达", "缺失", "未发现明显流程图或流程说明。", "补充采集、分析、处置和审计闭环流程。"))

    detail_checks = [
        ("方案深度 - 输入输出", input_output_hits, "输入、输出、处理流程、调用系统、证据和审批点"),
        ("方案深度 - 集成边界", integration_hits, "集成对象、对接方式、API/Webhook、工单、SOAR、SIEM/EDR/日志平台"),
        ("方案深度 - 指标", metric_hits, "耗时、比例、采纳率、接管率、时长等可衡量指标"),
    ]
    for area, hits, expected in detail_checks:
        if hits >= 8:
            status = "通过"
            finding = f"发现 {hits} 处相关信号，覆盖较充分。"
            fix = "继续结合客户基线和产品能力细化。"
        elif hits >= 3:
            status = "部分通过"
            finding = f"发现 {hits} 处相关信号，但可能不够系统。"
            fix = f"补充{expected}。"
        else:
            status = "缺失"
            finding = f"仅发现 {hits} 处相关信号，深度不足。"
            fix = f"必须补充{expected}。"
        results.append(CheckResult(area, status, finding, fix))

    return results


def score_verdict(score: int, max_score: int, blocker_count: int) -> str:
    ratio = score / max_score if max_score else 0
    if blocker_count >= 5 or ratio < 0.55:
        return "需要大幅修改"
    if blocker_count >= 2 or ratio < 0.75:
        return "需要小幅修改"
    return "可以使用"


def status_rank(status: str) -> int:
    return {"缺失": 0, "部分通过": 1, "通过": 2, "不适用": 3}.get(status, 9)


def build_report(input_path: Path, text: str) -> str:
    compact = normalize(text)
    section_results, section_score, section_max = evaluate_items(compact, REQUIRED_SECTIONS, "章节完整性")
    control_results, control_score, control_max = evaluate_items(compact, AGENT_SECURITY_CONTROLS, "智能体安全控制")
    source_result = evaluate_sources(compact)
    lazy_results = evaluate_lazy_patterns(compact)
    depth_results = evaluate_depth(text, compact)

    all_results = section_results + control_results + [source_result] + lazy_results + depth_results
    blocker_count = sum(1 for item in all_results if item.status == "缺失")
    partial_count = sum(1 for item in all_results if item.status == "部分通过")
    total_score = section_score + control_score
    total_max = section_max + control_max
    verdict = score_verdict(total_score, total_max, blocker_count)

    priority = sorted(
        [item for item in all_results if item.status in {"缺失", "部分通过"}],
        key=lambda item: (status_rank(item.status), item.area),
    )[:8]

    lines = [
        "# 智能体安全产品解决方案审核报告",
        "",
        f"- 被审核文件：`{input_path}`",
        f"- 总体结论：**{verdict}**",
        f"- 规则得分：**{total_score}/{total_max}**",
        f"- 缺失项：**{blocker_count}**",
        f"- 部分通过项：**{partial_count}**",
        "",
        "## 优先修复问题",
        "",
    ]

    if priority:
        for index, item in enumerate(priority, 1):
            lines.append(f"{index}. **{item.area}**（{item.status}）：{item.fix}")
    else:
        lines.append("未发现需要优先修复的问题。")

    lines.extend(
        [
            "",
            "## 明细检查表",
            "",
            "| 检查领域 | 结果 | 发现 | 修复建议 |",
            "| --- | --- | --- | --- |",
        ]
    )

    for item in all_results:
        lines.append(f"| {item.area} | {item.status} | {item.finding} | {item.fix} |")

    lines.extend(
        [
            "",
            "## 使用建议",
            "",
            "- 对 `缺失` 项优先补章节或补段落。",
            "- 对 `部分通过` 项优先补客户背景、系统边界、执行流程、审批点和指标。",
            "- 背景、合规、威胁态势和 AI 安全风险内容需要补充权威来源。",
            "- 最终交付前仍需人工复核产品能力、客户约束、接口事实和商务边界。",
            "",
        ]
    )
    return "\n".join(lines)


def parse_args() -> argparse.Namespace:
    parser = argparse.ArgumentParser(description="审核智能体安全产品解决方案文档。")
    parser.add_argument("input", help="待审核的 Markdown 或文本方案文件路径。")
    parser.add_argument("-o", "--output", help="审核报告输出路径，默认与输入文件同目录。")
    return parser.parse_args()


def main() -> int:
    configure_console()
    args = parse_args()
    input_path = Path(args.input).expanduser().resolve()
    if not input_path.exists():
        print(f"文件不存在：{input_path}", file=sys.stderr)
        return 2
    if not input_path.is_file():
        print(f"不是文件：{input_path}", file=sys.stderr)
        return 2

    text = read_text(input_path)
    report = build_report(input_path, text)
    output_path = Path(args.output).expanduser().resolve() if args.output else input_path.with_name(f"{input_path.stem}.audit.md")
    output_path.write_text(report, encoding="utf-8")
    print(f"审核完成：{output_path}")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
