---
name: agent-security-solution-writer
description: 创建、补全、检索素材并评审通用智能体安全产品解决方案，最终交付 Word 格式方案文档。适用于需要基于固定模板编写面向客户的解决方案、检索权威网络安全网站作为背景素材、将客户沟通纪要转化为智能体安全产品方案、检查方案是否完整以及 AI 是否偷懒、最终审核方案逻辑合理性、技术可行性、风险表述、引用质量、中文商务表达质量和 DOCX 交付质量的场景。
---

# 智能体安全产品解决方案写作

版权归属：zhengcandan

## 概述

使用本技能编写、补全和审核面向客户的通用智能体安全产品解决方案。每次任务都按四段式处理：先按模板写方案母稿，再做完整性校验，然后生成 Word 文档，最后做合理性、技术可行性、语言质量和交付格式总审。

默认交付物是 `.docx` Word 文档。Markdown 可作为中间母稿、审核输入或协作草稿，但不能作为完整方案的最终交付形态，除非用户明确只要 Markdown。

## 必须执行的流程

1. 明确方案上下文。
   - 从用户输入中识别客户行业、业务场景、现有系统、安全痛点、目标智能体能力、部署约束、关键干系人和期望输出格式。
   - 如果关键信息缺失，不要直接停住；可以基于明确假设继续写，并列出需要补充确认的问题。

2. 读取相关参考文件。
   - 写项目背景、政策合规、威胁态势、行业趋势或任何需要外部证据的内容前，读取 `references/authoritative-source-research.md`。
   - 起草或重构方案前，读取 `references/solution-template.md`。
   - 用户要求“完整方案”“解决方案”“售前方案”或未明确要求简版时，读取 `references/deep-solution-writing.md`，按深度方案要求展开。
   - 编写典型应用场景前，按客户需求读取 `references/scenarios/` 下对应场景文件。
   - 检查方案是否完整、AI 是否偷懒前，读取 `references/completeness-checklist.md`。
   - 做最终评审、润色或专家级质量判断前，读取 `references/final-review-rubric.md`。
   - 需要生成正式 Word 交付物时，使用 `scripts/solution_docx_builder.py` 将 Markdown 母稿转换为 `.docx`。
   - 需要生成架构图图片时，使用 `scripts/architecture_diagram_builder.py` 输出 PNG，并插入 Word 方案。

3. 在需要时检索权威背景素材。
   - 优先使用监管机构、国家漏洞与应急响应平台、标准组织、国际公认安全框架和一手研究报告。
   - 记录来源标题、发布机构、URL、发布日期或访问日期，以及可用于方案的观点。
   - 用来源支撑项目背景和建设必要性，不要为了堆材料而引用。
   - 当用户提供了素材清单、URL 列表、`.txt`、`.md` 或 `.csv` 来源文件时，优先调用 `scripts/source_table_builder.py` 整理为标准 Markdown 来源表。

4. 起草或修改方案。
   - 优先遵循固定模板，除非用户提供了客户指定模板。
   - 保持表述有依据。不要虚构产品资质、客户案例、集成能力、性能数据、合规结论或完全自主处置效果。
   - 同时面向客户管理层和技术评审者，讲清业务价值、技术架构、实施路径、安全治理和可衡量成效。
   - 除非用户明确要求简版，否则不要输出只有概要的短方案；关键章节必须包含架构图、流程图、正文论述、输入输出、集成边界、审批点和指标。
   - 不要用大量表格替代正文。表格用于归纳，正式方案必须有连续的方案阐述、设计说明和落地论证。
   - 不要使用裸露的 `A -> B -> C` 文本作为正式流程；应使用 Mermaid 图、正式步骤说明或图文结合。
   - 对“完整方案”“售前方案”“对外方案”类请求，默认按 40 到 50 页文档容量组织；如果对话一次无法承载，应优先生成独立 Markdown 母稿，再转换为 DOCX 文档，不要压缩成聊天短答。
   - 当用户提供了客户输入卡片、会议纪要或需求说明，并需要选择典型应用场景时，优先调用 `scripts/scenario_picker.py` 推荐场景库文件，再读取对应 `references/scenarios/` 文件进行改写。

5. 生成 Word 交付物。
   - 对正式方案、对外方案、售前方案、投标/交流材料，最终必须生成 `.docx`。
   - 优先先生成结构完整的 Markdown 母稿，再调用 `scripts/solution_docx_builder.py` 转换为 Word。
   - Word 文档应包含封面、目录、页眉页脚、标题层级、图表标题、表格样式和正式商务排版。
   - Word 字体和版式默认参考客户对外方案模板风格：A4 页面，正文宋体小四（12 磅），1.5 倍行距，两端对齐，段落首行缩进两字符，标题黑色加粗。
   - 方案中凡是涉及总体架构、数据流、任务流、处置闭环、部署关系、安全治理闭环、系统集成关系等图示内容，都应调用 `scripts/architecture_diagram_builder.py` 生成 PNG 图片并插入 Word，不能只保留文字描述或 Mermaid 原始代码。
   - Mermaid 图在 Word 中不能只保留原始代码。若无法渲染为图片，应至少转换为图示占位块、图题和节点说明，并提示后续可替换为企业标准制图。
   - 生成 DOCX 后，若环境具备文档渲染能力，应渲染检查页面；如果环境不支持渲染，也要检查 DOCX 是否可打开、标题层级是否正确、表格是否生成、元数据时间是否符合要求。

6. 执行完整性校验。
   - 逐项检查必要章节和关键要点。
   - 每项标记为 `通过`、`部分通过`、`缺失` 或 `不适用`。
   - 对每个 `部分通过` 或 `缺失` 项给出具体修复建议或可替换段落。
   - 专门识别 AI 偷懒问题：泛泛而谈、重复套话、缺少客户上下文、收益空泛、架构模糊、无依据承诺、没有实施细节。
   - 当用户提供了 `.md` 或 `.txt` 方案文件时，可运行 `scripts/audit_solution.py` 生成规则化审核报告，再结合人工判断补充评审意见。

7. 执行最终专家评审。
   - 审查业务逻辑、技术可行性、客户适配度、安全治理、实施路径、风险措辞和中文表达。
   - 改写拗口、重复、过度承诺或销售味过重的表达。
   - 检查 Word 交付物是否具备封面、目录、图表、页眉页脚、章节层级和正式版式。
   - 最后给出简洁的质量结论和剩余假设。

## 输出模式

当用户要求“写方案”时，输出：
- 客户输入摘要
- 假设与缺失信息
- 如果用户提供了客户输入卡片、会议纪要或需求说明，可先调用 `scripts/scenario_picker.py` 推荐典型应用场景
- 如果用户提供了权威素材清单或来源文件，可先调用 `scripts/source_table_builder.py` 整理来源表
- 按模板生成的完整方案正文
- 除非用户要求简版，否则按“标准售前方案”深度展开，避免只给概要
- 正式交付时调用 `scripts/solution_docx_builder.py` 生成 `.docx` 文件，并将 Word 文件作为最终交付物
- 如用户要求，或方案风险较高时，附完整性检查结果

当用户要求“整理素材”“生成参考资料表”“整理权威来源”时，输出：
- 优先调用 `scripts/source_table_builder.py`
- 标准 Markdown 来源表
- 来源质量提醒和仍需补充的字段

当用户要求“检查”“评审”“审核”“看看 AI 有没有偷懒”时，输出：
- 如果用户提供了 `.md` 或 `.txt` 方案文件，优先调用 `scripts/audit_solution.py` 生成规则化审核报告，并基于报告继续做人工判断
- 完整性检查结果
- AI 偷懒问题
- 合理性评审
- 具体修改建议或重写后的段落

当用户要求“推荐场景”“选场景”“根据客户需求匹配场景”时，输出：
- 优先调用 `scripts/scenario_picker.py`
- 推荐场景排名、命中关键词、命中系统和对应场景库文件
- 需要进一步向客户确认的问题

当用户提供已有文档时：
- 保留有价值的结构和客户化内容。
- 不要默认全文重写；优先修补薄弱章节、补齐缺失内容，并提供评审表。
- 如果已有文档是 Word 模板或客户指定版式，应尽量保留模板风格，并将新方案内容落到 Word 文档中。

## 质量底线

优秀的方案必须做到：
- 将客户痛点与智能体安全产品能力对应起来。
- 当用户要求基于证据写作时，使用权威外部素材支撑背景、趋势、威胁和合规判断。
- 解释智能体如何被治理、授权、审计、评估和约束。
- 在相关场景中说明与 IAM、知识库、SIEM、SOAR、工单、CMDB、API 网关、数据平台和安全工具的集成关系。
- 对高风险操作说明人工审批和兜底机制。
- 覆盖部署、实施、运营、指标和风险控制。
- 最终交付 Word 文档，不只交付聊天回复或 Markdown 草稿。
- 避免“消除所有风险”“完全替代分析师”“100% 准确”等绝对化安全承诺。

## 参考文件

- `references/solution-template.md`：固定写作结构和章节级写作要求。
- `references/deep-solution-writing.md`：深度售前方案写作要求，用于避免方案过短、过浅、只有框架没有细节。
- `references/authoritative-source-research.md`：权威来源类别、检索流程、引用规则和来源到章节的映射。
- `references/scenarios/`：常用智能体安全应用场景库，可用于补充典型场景章节。
- `references/completeness-checklist.md`：完整性和反 AI 偷懒检查清单。
- `references/final-review-rubric.md`：最终专家评审标准和语言润色要求。

## 脚本

- `scripts/audit_solution.py`：对 Markdown 或文本方案进行规则化审核，检查章节完整性、智能体安全控制点、权威来源线索、AI 偷懒表达和绝对化承诺。
- `scripts/source_table_builder.py`：将检索到的权威网络安全素材整理为 Markdown 来源表，支持 `发布机构 | 标题 | URL | 可用观点 | 用于章节 | 日期` 文本格式、键值块和 CSV。
- `scripts/scenario_picker.py`：根据客户输入卡片、会议纪要或需求说明中的关键词，推荐匹配的智能体安全应用场景和对应场景库文件。
- `scripts/architecture_diagram_builder.py`：生成智能体安全产品方案图 PNG，支持总体架构图、数据流图、处置闭环图、安全治理闭环图、内置模板和自定义 JSON 输入，可用于 Word 方案插图。
- `scripts/solution_docx_builder.py`：将完整方案 Markdown 母稿转换为正式 Word 文档，生成封面、目录、页眉页脚、标题层级、表格样式和图示占位说明；默认参考客户对外方案模板的 A4、宋体正文和黑色标题样式。

脚本使用示例：

```bash
# 审核方案，默认在同目录生成“方案文件名.audit.md”
python scripts/audit_solution.py 方案文件.md

# 审核方案，并指定审核报告输出位置
python scripts/audit_solution.py 方案文件.md -o 审核报告.md

# 整理权威素材清单，生成 Markdown 来源表
python scripts/source_table_builder.py 素材清单.txt -o 来源表.md

# 整理权威素材清单，并将默认“用于章节”设置为“项目背景”
python scripts/source_table_builder.py 素材清单.txt --chapter 项目背景

# 根据客户输入卡片推荐典型应用场景
python scripts/scenario_picker.py 客户输入卡片.md -o 场景推荐.md

# 使用内置模板生成态势感知智能体总体架构图
python scripts/architecture_diagram_builder.py -o 架构图.png --template situational-awareness

# 生成自定义架构 JSON 示例
python scripts/architecture_diagram_builder.py --write-sample-json 架构图示例.json

# 使用自定义 JSON 生成架构图
python scripts/architecture_diagram_builder.py -i 架构图示例.json -o 架构图.png

# 将完整方案 Markdown 母稿生成 Word 文档
python scripts/solution_docx_builder.py 方案文件.md -o 方案文件.docx

# 生成 Word 文档，并指定封面标题、版本和编制时间
python scripts/solution_docx_builder.py 方案文件.md -o 方案文件.docx --title 智能体安全产品解决方案 --version V1.0 --date-text 2026年4月
```

脚本输出只能作为第一轮质量门禁。最终方案仍需要结合客户实际、产品真实能力、接口事实、商务边界和 Word 版式效果进行人工复核。

