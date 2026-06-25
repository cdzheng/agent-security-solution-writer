#!/usr/bin/env python3
"""Recommend scenario references for an agent security solution."""
# Copyright: zhengcandan

from __future__ import annotations

import argparse
import re
import sys
from dataclasses import dataclass
from pathlib import Path


@dataclass(frozen=True)
class ScenarioRule:
    name: str
    file: str
    description: str
    keywords: tuple[str, ...]
    systems: tuple[str, ...]
    questions: tuple[str, ...]


SCENARIOS = [
    ScenarioRule(
        name="安全知识问答智能体",
        file="security-knowledge-qa-agent.md",
        description="适用于安全制度、流程、产品手册、历史工单和专家经验分散，需要统一问答口径的场景。",
        keywords=("知识库", "知识问答", "制度", "流程", "手册", "FAQ", "经验", "查询", "咨询", "培训", "一线", "口径"),
        systems=("知识库", "文档管理", "工单", "IAM", "SSO"),
        questions=("客户有哪些已批准入库的安全制度和知识文档？", "不同角色能访问的知识范围是否不同？"),
    ),
    ScenarioRule(
        name="告警研判智能体",
        file="alert-triage-agent.md",
        description="适用于告警量大、误报多，需要跨 SIEM、EDR、NDR、WAF、资产和情报系统做初筛研判的场景。",
        keywords=("告警", "误报", "研判", "初筛", "SOC", "态势感知", "安全运营", "日志", "事件", "关联分析", "高危告警"),
        systems=("SIEM", "SOAR", "EDR", "XDR", "NDR", "WAF", "日志平台", "CMDB", "威胁情报"),
        questions=("现有告警来源有哪些？", "哪些处置动作允许自动建议但必须人工审批？"),
    ),
    ScenarioRule(
        name="威胁情报分析智能体",
        file="threat-intel-agent.md",
        description="适用于多源威胁情报、IOC、攻击技术和本地资产/日志/告警关联分析场景。",
        keywords=("威胁情报", "情报", "IOC", "攻击组织", "攻击技术", "ATT&CK", "攻击链", "IP", "域名", "哈希", "木马", "黑名单"),
        systems=("威胁情报平台", "SIEM", "EDR", "XDR", "沙箱", "MITRE", "日志平台", "资产系统"),
        questions=("客户已有哪类威胁情报来源？", "情报命中后是否需要生成检测规则或阻断建议？"),
    ),
    ScenarioRule(
        name="漏洞处置智能体",
        file="vulnerability-remediation-agent.md",
        description="适用于漏洞数量多、修复优先级难判断、需要结合资产重要性和暴露面生成修复工单的场景。",
        keywords=("漏洞", "CVE", "CNVD", "CNNVD", "补丁", "修复", "复扫", "基线", "暴露面", "优先级", "SLA", "整改"),
        systems=("漏洞扫描", "漏洞管理", "CMDB", "资产系统", "补丁管理", "工单", "配置基线"),
        questions=("漏洞优先级是否需要结合资产重要性和业务系统等级？", "修复动作是否需要变更审批窗口？"),
    ),
    ScenarioRule(
        name="合规与报告生成智能体",
        file="compliance-report-agent.md",
        description="适用于合规检查、安全运营报告、整改跟踪报告和管理层汇报材料生成场景。",
        keywords=("合规", "审计", "报告", "周报", "月报", "季报", "等保", "检查", "整改", "监管", "汇报", "材料"),
        systems=("合规知识库", "报告模板", "SIEM", "漏洞管理", "工单", "资产系统", "数据分析"),
        questions=("客户需要生成哪些固定报告？", "报告数据来源和统计口径是否已经明确？"),
    ),
    ScenarioRule(
        name="应急响应智能体",
        file="incident-response-agent.md",
        description="适用于安全事件发生后的信息收集、影响分析、处置建议、沟通记录和复盘报告场景。",
        keywords=("应急", "响应", "处置", "事件", "入侵", "勒索", "攻击", "隔离", "阻断", "恢复", "复盘", "预案", "时间线"),
        systems=("SIEM", "EDR", "XDR", "NDR", "SOAR", "IAM", "CMDB", "工单", "通知系统", "备份"),
        questions=("客户是否已有应急预案和事件分级标准？", "哪些应急动作需要业务负责人审批？"),
    ),
]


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
    return re.sub(r"\s+", " ", text).lower()


def count_hits(text: str, keywords: tuple[str, ...]) -> tuple[int, list[str]]:
    hits: list[str] = []
    score = 0
    for keyword in keywords:
        keyword_lower = keyword.lower()
        count = text.count(keyword_lower)
        if count:
            hits.append(keyword)
            score += count
    return score, hits


def pick_scenarios(text: str, limit: int) -> list[dict[str, object]]:
    compact = normalize(text)
    results: list[dict[str, object]] = []
    for scenario in SCENARIOS:
        keyword_score, keyword_hits = count_hits(compact, scenario.keywords)
        system_score, system_hits = count_hits(compact, scenario.systems)
        score = keyword_score * 2 + system_score
        if score <= 0:
            continue
        results.append(
            {
                "scenario": scenario,
                "score": score,
                "keyword_hits": keyword_hits,
                "system_hits": system_hits,
            }
        )

    results.sort(key=lambda item: (-int(item["score"]), str(item["scenario"].name)))
    return results[:limit]


def build_report(input_path: Path, picked: list[dict[str, object]], scenario_dir: str) -> str:
    lines = [
        "# 智能体安全应用场景推荐",
        "",
        f"- 输入文件：`{input_path}`",
        f"- 场景库目录：`{scenario_dir}`",
        "",
    ]

    if not picked:
        lines.extend(
            [
                "未匹配到明确场景。",
                "",
                "建议补充客户痛点、现有系统、目标能力和合规要求后重新运行。",
                "",
            ]
        )
        return "\n".join(lines)

    lines.extend(
        [
            "## 推荐场景",
            "",
            "| 排名 | 场景 | 分数 | 场景文件 | 命中关键词 | 命中系统 | 推荐理由 |",
            "| --- | --- | --- | --- | --- | --- | --- |",
        ]
    )

    all_questions: list[str] = []
    for index, item in enumerate(picked, 1):
        scenario = item["scenario"]
        assert isinstance(scenario, ScenarioRule)
        all_questions.extend(scenario.questions)
        keyword_hits = "、".join(item["keyword_hits"]) if item["keyword_hits"] else "-"
        system_hits = "、".join(item["system_hits"]) if item["system_hits"] else "-"
        lines.append(
            f"| {index} | {scenario.name} | {item['score']} | `{scenario_dir}/{scenario.file}` | {keyword_hits} | {system_hits} | {scenario.description} |"
        )

    lines.extend(["", "## 建议写入方案的位置", ""])
    for item in picked:
        scenario = item["scenario"]
        assert isinstance(scenario, ScenarioRule)
        lines.append(f"- 在“典型应用场景”章节中引用 `{scenario.file}`，并结合客户行业、现有系统和产品真实能力改写。")

    lines.extend(["", "## 待确认问题", ""])
    seen: set[str] = set()
    for question in all_questions:
        if question in seen:
            continue
        seen.add(question)
        lines.append(f"- {question}")

    lines.extend(
        [
            "",
            "## 使用提醒",
            "",
            "- 本脚本只做关键词推荐，不替代方案工程师判断。",
            "- 如果客户明确指定场景，以客户要求优先。",
            "- 场景内容必须结合客户实际系统、数据边界、审批要求和产品能力改写。",
            "",
        ]
    )
    return "\n".join(lines)


def parse_args() -> argparse.Namespace:
    parser = argparse.ArgumentParser(description="根据客户材料推荐智能体安全应用场景。")
    parser.add_argument("input", help="客户输入卡片、会议纪要或需求说明文件。")
    parser.add_argument("-o", "--output", help="输出 Markdown 推荐报告路径，默认输出到终端。")
    parser.add_argument("--limit", type=int, default=4, help="最多推荐多少个场景，默认 4。")
    parser.add_argument(
        "--scenario-dir",
        default="references/scenarios",
        help="报告中展示的场景库目录，默认 references/scenarios。",
    )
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
    picked = pick_scenarios(text, max(args.limit, 1))
    report = build_report(input_path, picked, args.scenario_dir)

    if args.output:
        output_path = Path(args.output).expanduser().resolve()
        output_path.write_text(report, encoding="utf-8")
        print(f"场景推荐报告已生成：{output_path}")
    else:
        print(report)
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
