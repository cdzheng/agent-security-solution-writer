# 智能体安全产品解决方案写作技能包使用手册

版本：V1.2

版权归属：zhengcandan

适用对象：解决方案工程师、售前顾问、安全产品经理、交付顾问、需要编写或审核智能体安全产品解决方案的团队成员。

## 1. 技能包简介

`agent-security-solution-writer` 是用于编写、补全、检索素材、评审并生成 Word 交付物的通用智能体安全产品解决方案技能包。

它主要解决三个问题：

- 基于固定模板编写智能体安全产品解决方案。
- 检查方案是否完整，识别 AI 是否偷懒、泛泛而谈或缺少关键章节。
- 对方案做最终合理性、技术可行性、引用质量、中文表达和 Word 交付格式审核。

该技能包的默认最终交付物是 `.docx` Word 文档。Markdown 可以作为内容母稿、审核输入和协作草稿，但不应作为正式对外方案的唯一交付形态，除非使用者明确只需要 Markdown。

该技能包不只是提示词模板，还包含场景库、权威素材检索指南和可执行脚本，适合在团队内部共享复用。

## 2. 跨平台加载说明

本技能包按通用文件结构组织，不绑定某一个智能体平台。OpenClaw、Qlcaw 或其他支持读取 Markdown 指令、参考资料和本地脚本的智能体框架，都可以按以下方式加载：

- 将整个 `agent-security-solution-writer/` 目录放入平台约定的 skills、agents、tools 或 extensions 目录。
- 让智能体优先读取 `SKILL.md` 作为主说明文件。
- 需要写方案时读取 `references/solution-template.md` 和 `references/deep-solution-writing.md`。
- 需要审核时调用 `scripts/audit_solution.py`。
- 需要整理来源时调用 `scripts/source_table_builder.py`。
- 需要推荐场景时调用 `scripts/scenario_picker.py`。
- 需要生成架构图时调用 `scripts/architecture_diagram_builder.py`。
- 需要生成 Word 时调用 `scripts/solution_docx_builder.py`。

`agents/openai.yaml` 只是面向部分平台的界面适配示例，不是运行本技能包的必要文件。其他平台可以忽略该文件，或按自身规范改写适配配置。

## 3. 目录结构

```text
agent-security-solution-writer/
  SKILL.md
  agents/
    openai.yaml
  references/
    solution-template.md
    authoritative-source-research.md
    completeness-checklist.md
    final-review-rubric.md
    scenarios/
      security-knowledge-qa-agent.md
      alert-triage-agent.md
      threat-intel-agent.md
      vulnerability-remediation-agent.md
      compliance-report-agent.md
      incident-response-agent.md
  scripts/
    audit_solution.py
    source_table_builder.py
    scenario_picker.py
    architecture_diagram_builder.py
    solution_docx_builder.py
```

## 4. 核心能力

### 4.1 方案编写

基于 `references/solution-template.md` 中的标准模板，生成完整的智能体安全产品解决方案。

适用场景：

- 客户要求提供智能体安全产品建设方案。
- 需要把客户访谈纪要整理成正式售前方案。
- 需要从通用模板扩展出客户化方案。

主要输出：

- 客户输入摘要
- 假设与缺失信息
- 项目背景
- 客户现状与挑战
- 建设目标
- 总体架构
- 核心能力设计
- 典型应用场景
- 集成方案
- 安全与治理设计
- 部署方案
- 实施路径
- 运营与持续优化
- 预期收益与指标
- 风险与保障措施

### 4.2 权威素材整理

基于 `references/authoritative-source-research.md`，指导用户从权威网络安全网站中寻找项目背景、政策合规、威胁态势、AI 安全治理等素材。

推荐来源包括：

- 国家互联网信息办公室
- 工业和信息化部
- 公安部
- 中国政府网
- 全国人大网
- 全国信息安全标准化技术委员会 TC260
- 国家互联网应急中心 CNCERT
- CNVD
- CNNVD
- NIST
- CISA
- MITRE ATT&CK
- MITRE ATLAS
- OWASP
- ENISA

### 4.3 场景推荐

基于客户输入卡片、会议纪要或需求说明，推荐适合写入方案的智能体安全应用场景。

当前内置 6 个场景：

- 安全知识问答智能体
- 告警研判智能体
- 威胁情报分析智能体
- 漏洞处置智能体
- 合规与报告生成智能体
- 应急响应智能体

### 4.4 方案审核

基于 `references/completeness-checklist.md` 和 `references/final-review-rubric.md`，检查方案是否完整、是否空泛、是否存在不合理承诺。

重点检查：

- 必要章节是否完整
- 智能体安全控制点是否覆盖
- 是否有权威来源支撑
- 是否存在 AI 偷懒表达
- 是否存在绝对化安全承诺
- 技术架构是否合理
- 场景是否有输入、流程、输出、审批点和价值指标

### 4.5 Word 文档生成

基于 `scripts/solution_docx_builder.py`，将完整 Markdown 母稿转换为正式 Word 文档。

Word 文档默认包含：

- 封面
- 目录
- 页眉页脚
- 标题层级
- 正文排版
- 表格样式
- 图示占位与图题说明
- 文档元数据时间

默认字体和版式参考客户对外方案模板：

- 页面：A4。
- 页边距：上下约 1 英寸，左右约 1.25 英寸。
- 正文：宋体，小四（12 磅），1.5 倍行距，两端对齐，段落首行缩进两字符。
- 一级标题：约 22 磅，黑色，加粗。
- 二级标题：约 16 磅，黑色，加粗。
- 三级标题：约 15 磅，黑色，加粗。
- 表格：保留网格线、表头底色和适当内边距。

适用场景：

- 对外客户交流方案
- 售前解决方案
- 投标或项目建议书底稿
- 需要共享给客户或内部评审的正式 Word 文档

### 4.6 架构图生成

基于 `scripts/architecture_diagram_builder.py`，生成可插入 Word 方案的各类方案图 PNG。凡是方案内容涉及总体架构、数据流、任务流、联动处置、部署关系、安全治理闭环或系统集成关系，都应尽量生成图，而不是只写文字说明。

支持两种方式：

- 使用内置模板快速生成，例如态势感知智能体总体架构、通用智能体安全产品总体架构。
- 使用自定义 JSON 描述标题、层级和节点，生成客户化架构图。

适用场景：

- 总体架构设计章节
- 数据采集与治理架构
- 数据流与任务流
- 联动处置闭环
- 安全治理闭环
- 智能体编排架构
- 安全治理与工具调用架构

## 5. 典型工作流

### 5.1 从客户纪要到方案初稿

适用情况：已有客户访谈记录、会议纪要或需求说明。

推荐流程：

```text
客户纪要
-> 使用 scenario_picker.py 推荐场景
-> 读取对应 scenarios 场景文件
-> 读取 solution-template.md
-> 编写 Markdown 方案母稿
-> 使用 audit_solution.py 审核
-> 根据审核结果补全和润色
-> 使用 solution_docx_builder.py 生成 Word 文档
-> 检查 Word 版式和交付质量
```

建议提示词：

```text
加载 `agent-security-solution-writer` 技能包后，根据以下客户会议纪要编写一份智能体安全产品解决方案。
请先识别客户痛点和推荐应用场景，再按模板生成方案。
```

### 5.2 从权威素材到项目背景

适用情况：需要为方案背景、政策合规、威胁态势寻找依据。

推荐流程：

```text
收集权威网站链接和观点
-> 使用 source_table_builder.py 生成来源表
-> 根据来源表编写项目背景
-> 在方案中保留资料来源或参考资料
```

建议提示词：

```text
加载 `agent-security-solution-writer` 技能包后，整理以下权威网络安全素材，并生成可用于解决方案项目背景章节的参考资料表。
```

### 5.3 审核已有方案

适用情况：已有 `.md` 或 `.txt` 方案文档，需要检查完整性和质量。

推荐流程：

```text
已有方案文件
-> 使用 audit_solution.py 生成审核报告
-> 对缺失项和部分通过项补内容
-> 使用 final-review-rubric.md 做最终评审
```

建议提示词：

```text
加载 `agent-security-solution-writer` 技能包后，审核这份智能体安全产品解决方案是否完整，重点检查 AI 是否偷懒、是否缺少安全治理、是否存在不合理承诺。
```

### 5.4 从方案母稿生成 Word

适用情况：已有 `.md` 方案母稿，需要生成正式 `.docx`。

推荐流程：

```text
Markdown 方案母稿
-> 使用 audit_solution.py 先做内容审核
-> 根据审核结果补齐内容
-> 使用 solution_docx_builder.py 生成 Word
-> 检查封面、目录、标题层级、图表和页眉页脚
-> 将 Word 文档作为最终交付物
```

建议提示词：

```text
加载 `agent-security-solution-writer` 技能包后，将这份方案母稿生成正式 Word 文档，要求保留标题层级、表格、图示说明和页眉页脚。
```

## 6. 脚本说明

### 6.1 audit_solution.py

用途：审核方案文档，生成 Markdown 审核报告。

适用输入：

- `.md`
- `.txt`

检查内容：

- 章节完整性
- 智能体安全控制点
- 权威来源线索
- AI 偷懒表达
- 空泛收益表达
- 绝对化承诺

使用示例：

```bash
# 审核方案，默认在同目录生成“方案文件名.audit.md”
python scripts/audit_solution.py 方案文件.md

# 审核方案，并指定审核报告输出位置
python scripts/audit_solution.py 方案文件.md -o 审核报告.md
```

输出示例：

```text
总体结论：需要小幅修改
规则得分：42/56
缺失项：2
部分通过项：5
```

### 6.2 source_table_builder.py

用途：将权威素材整理为 Markdown 来源表。

适用输入：

- `.txt`
- `.md`
- `.csv`

推荐输入格式：

```text
发布机构 | 标题 | URL | 可用观点 | 用于章节 | 日期
OWASP | OWASP Top 10 for LLM Applications | https://owasp.org/... | 用于说明提示词注入风险 | 安全治理 | 访问日期：YYYY-MM-DD
```

使用示例：

```bash
# 整理权威素材清单，生成 Markdown 来源表
python scripts/source_table_builder.py 素材清单.txt -o 来源表.md

# 将默认“用于章节”设置为“项目背景”
python scripts/source_table_builder.py 素材清单.txt --chapter 项目背景
```

输出格式：

```markdown
| 来源 | 发布机构 | 日期 | URL | 可用观点 | 用于章节 |
| --- | --- | --- | --- | --- | --- |
```

### 6.3 scenario_picker.py

用途：根据客户材料推荐应用场景。

适用输入：

- 客户输入卡片
- 会议纪要
- 需求说明
- 项目背景材料

使用示例：

```bash
# 根据客户输入卡片推荐典型应用场景
python scripts/scenario_picker.py 客户输入卡片.md -o 场景推荐.md
```

输出内容：

- 推荐场景排名
- 匹配分数
- 对应场景库文件
- 命中关键词
- 命中系统
- 推荐理由
- 待确认问题

### 6.4 architecture_diagram_builder.py

用途：生成智能体安全产品解决方案图 PNG，包括总体架构图、数据流图、处置闭环图和治理闭环图。

适用输入：

- 内置模板
- 自定义 JSON

内置模板：

- `situational-awareness`：态势感知智能体总体架构。
- `agent-security`：通用智能体安全产品总体架构。
- `data-flow`：态势感知智能体数据与任务流。
- `response-loop`：联动处置闭环流程。
- `governance-loop`：智能体安全治理闭环。

使用示例：

```bash
# 使用态势感知智能体模板生成架构图
python scripts/architecture_diagram_builder.py -o 架构图.png --template situational-awareness

# 使用通用智能体安全产品模板生成架构图
python scripts/architecture_diagram_builder.py -o 智能体安全架构图.png --template agent-security

# 生成数据与任务流图
python scripts/architecture_diagram_builder.py -o 数据任务流图.png --template data-flow

# 生成联动处置闭环图
python scripts/architecture_diagram_builder.py -o 处置闭环图.png --template response-loop

# 生成安全治理闭环图
python scripts/architecture_diagram_builder.py -o 治理闭环图.png --template governance-loop

# 输出一份自定义 JSON 示例
python scripts/architecture_diagram_builder.py --write-sample-json 架构图示例.json

# 基于自定义 JSON 生成架构图
python scripts/architecture_diagram_builder.py -i 架构图示例.json -o 客户化架构图.png

# 指定配色和图片宽度
python scripts/architecture_diagram_builder.py -o 架构图.png --palette green --width 1800
```

自定义 JSON 示例：

```json
{
  "title": "客户化智能体安全架构图",
  "subtitle": "按客户系统和建设范围调整",
  "layers": [
    {"name": "用户入口", "nodes": ["安全运营人员", "管理人员", "API 入口"]},
    {"name": "智能体应用", "nodes": ["知识问答", "告警研判", "处置建议"]},
    {"name": "平台能力", "nodes": ["模型服务", "知识库", "工具网关", "审计服务"]},
    {"name": "对接系统", "nodes": ["SIEM", "SOAR", "EDR", "工单系统"]}
  ]
}
```

注意事项：

- 架构图脚本生成的是方案插图初稿，不替代企业标准 Visio/PPT 制图。
- 正式对外方案中应在图后补充每一层的职责、数据流向、调用关系和安全控制点。
- 如果客户已有标准模板或品牌规范，应按客户配色、字体和图形规范二次美化。

### 6.5 solution_docx_builder.py

用途：将完整方案 Markdown 母稿生成 Word 文档。

适用输入：

- `.md`

主要能力：

- 生成正式封面
- 生成目录导航
- 设置页眉页脚和页码
- 保留标题层级
- 转换 Markdown 表格
- 转换项目符号
- 将 Mermaid 图转换为 Word 图示占位块和节点说明
- 写入指定的封面日期和 docx 元数据时间

使用示例：

```bash
# 将完整方案 Markdown 母稿生成 Word 文档
python scripts/solution_docx_builder.py 方案文件.md -o 方案文件.docx

# 指定封面标题、版本和编制时间
python scripts/solution_docx_builder.py 方案文件.md -o 方案文件.docx --title 智能体安全产品解决方案 --version V1.0 --date-text 2026年4月

# 如果不希望脚本修改 docx 创建/修改时间，可传空 core-date
python scripts/solution_docx_builder.py 方案文件.md -o 方案文件.docx --core-date ""
```

注意事项：

- 该脚本用于生成正式 Word 初稿，不替代最终人工版式检查。
- 如果客户有指定 Word 模板，应优先保留客户模板样式，再把方案内容落入模板。
- Mermaid 图在脚本中默认转换为图示占位块和节点说明；正式提交客户前可替换为企业标准架构图。
- 生成 Word 后，应检查封面、目录、章节编号、表格、图题、页眉页脚和页数。

## 7. Reference 文件说明

### 7.1 solution-template.md

标准方案模板，定义完整解决方案结构。写新方案或重构旧方案时优先读取。

### 7.2 authoritative-source-research.md

权威素材检索指南，说明哪些网站适合作为背景、合规、威胁态势和 AI 安全治理来源。

### 7.3 completeness-checklist.md

完整性与反 AI 偷懒检查清单，用于检查方案是否缺章节、缺细节或存在空泛表达。

### 7.4 final-review-rubric.md

最终评审标准，用于从客户适配度、来源质量、方案逻辑、技术可行性、安全合规和语言质量等维度做总审。

### 7.5 scenarios/

场景库目录。写典型应用场景时，应先读取与客户需求匹配的场景文件，再结合客户实际改写。

## 8. 使用规范

### 8.1 不允许虚构

不得虚构以下内容：

- 产品认证
- 客户案例
- 接口能力
- 性能数据
- 合规结论
- 成功率
- 完全自主处置效果

### 8.2 不允许绝对化承诺

避免使用：

- 彻底解决
- 完全替代
- 百分百准确
- 零风险
- 一键实现全自动闭环
- 消除所有安全风险

推荐使用：

- 辅助提升
- 降低重复性工作量
- 缩短信息收集时间
- 增强可追溯性
- 在人工确认后执行
- 根据试运行数据持续优化

### 8.3 必须强调安全可控

智能体安全产品方案必须说明：

- 谁能使用智能体
- 智能体能访问哪些数据
- 智能体能调用哪些工具
- 哪些操作需要人工审批
- 如何记录日志和审计
- 如何引用证据来源
- 如何防护提示词注入
- 如何处理幻觉和不安全输出
- 如何人工接管和紧急停止

## 9. 交付质量标准

一份合格的智能体安全产品解决方案应满足：

- 客户背景清楚
- 痛点具体
- 建设目标可落地
- 架构分层明确
- 场景有流程、有输入、有输出、有审批点
- 安全治理单独成章
- 实施路径分阶段
- 收益有指标
- 风险有保障措施
- 背景和合规判断有权威来源
- 没有虚构能力和绝对化承诺
- 最终交付 Word 文档，不能只停留在聊天回复或 Markdown 草稿
- Word 文档包含封面、目录、页眉页脚、标题层级、图表和正式排版

## 10. 推荐使用顺序

第一次使用本技能包时，建议按以下顺序：

```text
1. 阅读 SKILL.md
2. 阅读 solution-template.md
3. 根据客户材料运行 scenario_picker.py
4. 根据权威素材运行 source_table_builder.py
5. 编写方案初稿
6. 运行 audit_solution.py
7. 根据 final-review-rubric.md 做最终审核
8. 运行 solution_docx_builder.py 生成 Word 文档
9. 检查 Word 版式并交付 .docx
```

## 11. 常见问题

### Q1：没有客户完整信息时能不能写？

可以，但必须列出假设和待确认问题。不要把假设写成事实。

### Q2：脚本审核报告能不能直接作为最终结论？

不能。脚本只是第一轮质量门禁，最终仍需要方案工程师结合客户实际、产品能力、接口事实和商务边界做判断。

### Q3：Markdown 和 Word 哪个是最终交付？

默认 Word 是最终交付。Markdown 主要用于内容生成、版本修改和自动审核。正式对外方案、售前方案、客户交流材料应生成 `.docx`。

### Q4：场景库内容能不能直接复制到方案？

不建议直接复制。应结合客户行业、现有系统、数据边界、审批要求和产品真实能力改写。

### Q5：权威来源必须每次都引用吗？

涉及项目背景、政策合规、威胁态势、AI 安全风险时建议引用。纯产品能力或内部实施计划不一定需要外部来源。

### Q6：这个技能包是否只能用于网络安全？

当前版本主要面向智能体安全产品和安全运营场景。如果用于其他行业智能体方案，需要扩展行业库和场景库。

## 12. 版本说明

V1.2 包含：

- 标准方案模板
- 权威素材检索指南
- 完整性与反 AI 偷懒检查清单
- 最终评审标准
- 6 个智能体安全场景库
- 5 个脚本工具：
  - `audit_solution.py`
  - `source_table_builder.py`
  - `scenario_picker.py`
  - `architecture_diagram_builder.py`
  - `solution_docx_builder.py`

后续可扩展方向：

- 行业库：政府、金融、能源、制造、医疗、教育
- 产品能力映射表
- 竞品对比辅助表
- Word 模板套版和企业标准图自动渲染
- PPT 汇报材料生成脚本
- 更细粒度的评分规则和审核报告模板
