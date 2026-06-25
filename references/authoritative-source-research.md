# 权威素材检索指南

当方案需要项目背景、趋势依据、合规背景、威胁态势、漏洞数据、AI 安全风险或标准支撑时，使用本指南。

## 检索原则

- 优先使用一手来源和官方来源，不优先使用媒体转述。
- 威胁态势、漏洞趋势、AI 治理和监管动态必须尽量使用近期来源。
- 法律、法规和标准可以作为稳定依据，但仍要确认是否已有新版本或修订。
- 区分事实和推断。基于来源做延展判断时，使用“基于……可以看出”“反映出……趋势”“可用于支撑……”等措辞。
- 不要引用无法支撑对应结论的来源。
- 不要虚构发布日期、统计数据、认证资质、客户案例或监管结论。

## 推荐权威来源类别

### 中国政策、法规与治理来源

用于合规背景、政策驱动、数据安全、个人信息保护、算法和 AI 治理、网络安全责任、关键信息基础设施等内容。

- 国家互联网信息办公室：https://www.cac.gov.cn/
- 工业和信息化部：https://www.miit.gov.cn/
- 公安部：https://www.mps.gov.cn/
- 中国政府网：https://www.gov.cn/
- 全国人大网法律法规数据库：https://www.npc.gov.cn/

常见素材方向：
- 《中华人民共和国网络安全法》
- 《中华人民共和国数据安全法》
- 《中华人民共和国个人信息保护法》
- 《关键信息基础设施安全保护条例》
- 《网络安全审查办法》
- 《生成式人工智能服务管理暂行办法》
- 数据出境、网络数据安全、算法备案、AI 治理相关通知和政策文件

### 中国标准、漏洞与应急响应平台

用于标准依据、基线要求、漏洞背景、应急响应和国内安全态势内容。

- 全国信息安全标准化技术委员会 TC260：https://www.tc260.org.cn/
- 全国标准信息公共服务平台：https://std.samr.gov.cn/
- 国家互联网应急中心 CNCERT：https://www.cert.org.cn/
- 国家信息安全漏洞共享平台 CNVD：https://www.cnvd.org.cn/
- 国家信息安全漏洞库 CNNVD：https://www.cnnvd.org.cn/

常见素材方向：
- GB/T 22239 网络安全等级保护基本要求
- GB/T 35273 个人信息安全规范
- 安全事件报告、漏洞通报、威胁监测、应急预警

### 国际安全框架与威胁知识来源

用于攻击技术分类、安全运营实践、漏洞利用背景和国际通用治理语言。

- NIST Cybersecurity and Privacy：https://www.nist.gov/cybersecurity-and-privacy
- NIST AI Risk Management Framework：https://www.nist.gov/itl/ai-risk-management-framework
- CISA：https://www.cisa.gov/
- MITRE ATT&CK：https://attack.mitre.org/
- MITRE ATLAS：https://atlas.mitre.org/
- FIRST：https://www.first.org/
- ENISA：https://www.enisa.europa.eu/

### AI 与大模型安全来源

用于智能体安全风险、大模型应用威胁建模、提示词注入、不安全工具调用、数据泄露、模型行为评估和 AI 治理。

- OWASP Top 10 for Large Language Model Applications：https://owasp.org/www-project-top-10-for-large-language-model-applications/
- OWASP Agentic AI Security Initiative：https://owasp.org/www-project-agentic-ai-security/
- NIST AI RMF：https://www.nist.gov/itl/ai-risk-management-framework
- MITRE ATLAS：https://atlas.mitre.org/

### 行业与厂商报告

只能作为趋势和案例背景的辅助来源，不可作为合规结论的唯一依据。

- Microsoft Digital Defense Report
- Google Cloud / Mandiant M-Trends
- CrowdStrike Global Threat Report
- Verizon Data Breach Investigations Report
- IBM Cost of a Data Breach Report
- Palo Alto Unit 42 报告

使用厂商报告时，必须标明发布机构，避免把厂商营销性表述写成中立事实。

## 来源与章节映射

- 项目背景：政策来源、威胁报告、AI 治理来源、安全运营相关报告。
- 客户挑战：结合客户沟通纪要、漏洞和威胁来源，以及 SOC/SIEM/SOAR 常见运营痛点。
- 建设目标：主要来自客户需求和治理要求。
- 架构与能力设计：结合产品事实、NIST/OWASP/MITRE 框架和内部产品资料。
- 安全治理：结合 OWASP 大模型风险、NIST AI RMF、MITRE ATLAS、最小权限原则，以及适用的国内数据安全和网络安全法规。
- 合规章节：只使用官方法律、法规、标准和监管通知。
- 预期收益：优先使用客户基线数据或保守假设。不要把外部统计数据写成项目承诺。

## 检索流程

1. 定义检索问题。
   - 示例：安全运营团队为什么需要智能体？
   - 示例：智能体产品需要治理哪些 AI 安全风险？
   - 示例：数据访问和审计涉及哪些合规背景？

2. 选择来源类别。
   - 政策合规：国内监管机构、法律法规和标准来源。
   - AI 安全：OWASP、NIST、MITRE ATLAS。
   - 威胁态势：CNCERT、CISA、ENISA、Mandiant、Verizon、Microsoft、CrowdStrike 等。

3. 检索并核验。
   - 优先使用官方网站搜索或限定域名搜索。
   - 检查发布机构、发布时间、页面标题，以及是否是一手来源。
   - 如果信息可能变化，写作前必须确认最新页面。

4. 提炼可用观点。
   - 每个来源保留 1 到 3 个简洁观点。
   - 记录该观点支撑方案中的哪个章节。
   - 避免长段引用，在方案中使用转述和归纳。

5. 带着可追溯性写作。
   - 输出格式允许时，加入脚注、尾注或“参考资料”章节。
   - 正式方案中优先使用来源说明，而不是堆砌链接。

## 素材记录格式

写作前使用下面的内部记录格式：

| 来源 | 发布机构 | 日期 | URL | 可用观点 | 用于章节 |
| --- | --- | --- | --- | --- | --- |
| OWASP 大模型应用安全风险 | OWASP | 发布日期或访问日期 | URL | 大模型应用面临提示词注入、不安全输出处理等风险。 | 安全治理 |

也可以先用 `scripts/source_table_builder.py` 将检索到的素材整理为标准 Markdown 表格。推荐输入格式：

```text
国家互联网信息办公室 | 生成式人工智能服务管理暂行办法 | https://www.cac.gov.cn/xxx | 用于说明生成式 AI 治理要求 | 项目背景 | 发布日期或访问日期
OWASP | OWASP Top 10 for LLM Applications | https://owasp.org/www-project-top-10-for-large-language-model-applications/ | 用于说明提示词注入、不安全输出处理等大模型应用风险 | 安全治理 | 访问日期：YYYY-MM-DD
```

也支持键值块：

```text
发布机构：OWASP
标题：OWASP Top 10 for LLM Applications
URL：https://owasp.org/www-project-top-10-for-large-language-model-applications/
可用观点：用于说明提示词注入、不安全输出处理等大模型应用风险
用于章节：安全治理
日期：访问日期：YYYY-MM-DD
```

## 中文方案引用方式

可采用以下任一方式：

行文内引用：
`根据国家互联网信息办公室发布的相关政策文件，企业在引入生成式人工智能能力时，需要关注数据安全、内容安全和可控可审计等要求。`

脚注式：
`资料来源：国家互联网信息办公室，《生成式人工智能服务管理暂行办法》，https://www.cac.gov.cn/`

参考资料式：
`[1] 国家互联网信息办公室，政策法规与通知公告，https://www.cac.gov.cn/`

## 背景段落写法

建议按这个结构写：

1. 宏观趋势或政策要求。
2. 安全运营面临的现实挑战。
3. 为什么智能体技术与该挑战相关。
4. 为什么必须同步强调治理和可控。

示例：

`随着网络安全监管、数据安全治理和安全运营精细化要求不断提升，企业需要在保障数据合规和操作可审计的前提下，提高安全事件研判、知识检索、流程处置和报告生成效率。与此同时，大模型与智能体技术正在从单轮问答走向任务规划、工具调用和流程协同，但其在企业安全场景中的应用必须同步解决权限边界、数据泄露、提示词注入、误操作和审计追踪等风险。因此，本方案以可控智能体为核心，将安全知识、业务流程和现有安全工具进行受控连接，形成面向安全运营场景的辅助分析与协同处置能力。`

## 红线

不要：
- 用非官方博客作为法律或合规依据。
- 使用没有日期的过期威胁统计数据。
- 在法规没有明确要求时，宣称法规要求购买某一类产品。
- 把厂商营销报告中的数字写成普遍事实。
- 引用涉密、非公开或无法验证的威胁情报。
- 从来源中复制大段文字放入方案。

