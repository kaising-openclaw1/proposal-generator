#!/usr/bin/env python3
"""
Proposal Generator - 自由职业项目报价与提案生成器

Usage:
    python proposal_generator.py "客户需求描述"
"""

from __future__ import annotations

import argparse
import re
import textwrap
from dataclasses import dataclass
from typing import Dict, List, Tuple


@dataclass
class ServicePackage:
    name: str
    price: str
    timeline: str
    scope: List[str]


@dataclass
class ProjectType:
    name: str
    keywords: List[str]
    packages: List[ServicePackage]
    deliverables: List[str]
    questions: List[str]
    risks: List[str]


PROJECT_TYPES: Dict[str, ProjectType] = {
    "automation": ProjectType(
        name="自动化脚本 / 工作流",
        keywords=["自动", "脚本", "excel", "表格", "批量", "定时", "通知", "微信提醒", "邮件", "workflow"],
        packages=[
            ServicePackage("基础版", "¥800 - ¥2,000", "2-4 天", ["单一流程自动化", "本地运行脚本", "基础使用文档"]),
            ServicePackage("标准版", "¥3,000 - ¥8,000", "5-10 天", ["多步骤自动化", "异常处理与日志", "定时任务", "部署指导"]),
            ServicePackage("高级版", "¥10,000 - ¥20,000+", "2-4 周", ["完整工作流系统", "Web 管理界面", "权限/告警/监控", "长期维护方案"]),
        ],
        deliverables=["可运行源代码", "配置说明", "部署文档", "测试样例", "操作录屏/截图说明"],
        questions=["数据来源是什么？是否需要登录？", "运行频率是实时、每天还是每周？", "异常时希望通过什么渠道通知？", "是否需要多人使用或权限控制？"],
        risks=["第三方网站反爬/验证码会影响稳定性", "账号登录类自动化需要客户提供测试账号", "需求范围变化会影响周期和报价"],
    ),
    "scraping": ProjectType(
        name="数据采集 / 竞品监控",
        keywords=["爬虫", "抓取", "采集", "竞品", "价格", "监控", "商品", "网页", "scrape", "crawler"],
        packages=[
            ServicePackage("基础版", "¥1,500 - ¥3,000", "3-5 天", ["1-2 个目标网站", "结构化 CSV/Excel 输出", "手动运行"]),
            ServicePackage("标准版", "¥5,000 - ¥12,000", "1-2 周", ["多站点采集", "定时任务", "数据库存储", "降价/变化提醒"]),
            ServicePackage("高级版", "¥15,000 - ¥35,000+", "3-5 周", ["反爬策略", "代理池", "Web 控制台", "API 输出", "监控告警"]),
        ],
        deliverables=["采集程序", "数据库/数据文件", "字段说明", "部署文档", "运行日志"],
        questions=["目标网站 URL 是哪些？", "需要采集哪些字段？", "每天大概采集多少条？", "是否允许使用代理或第三方服务？"],
        risks=["目标网站结构变化会造成维护成本", "验证码/登录/风控会提高复杂度", "需确认采集合规性和使用范围"],
    ),
    "rag": ProjectType(
        name="企业知识库 / RAG 问答系统",
        keywords=["知识库", "rag", "pdf", "文档", "问答", "内部资料", "客服知识", "检索", "向量"],
        packages=[
            ServicePackage("基础版", "¥5,000 - ¥10,000", "1-2 周", ["文档导入", "基础问答 API", "本地向量库", "Demo 页面"]),
            ServicePackage("标准版", "¥15,000 - ¥30,000", "3-5 周", ["多格式文档", "混合检索", "权限隔离", "Web 管理后台", "部署上线"]),
            ServicePackage("高级版", "¥50,000+", "6-10 周", ["企业级权限", "私有化部署", "审计日志", "多模型路由", "持续优化"]),
        ],
        deliverables=["知识库系统源码", "部署环境", "文档导入工具", "问答接口", "运维手册"],
        questions=["文档数量和格式？", "是否需要私有化部署？", "是否有权限分级？", "可使用哪些 LLM/API？"],
        risks=["答案质量依赖原始文档质量", "私有化部署会增加服务器和模型成本", "权限和合规要求需提前确认"],
    ),
    "agent": ProjectType(
        name="AI Agent / 智能客服 / 工具调用系统",
        keywords=["agent", "智能客服", "机器人", "chatbot", "工具调用", "openai", "claude", "deepseek", "客服", "助手"],
        packages=[
            ServicePackage("基础版", "¥3,000 - ¥8,000", "1-2 周", ["单渠道 Bot", "基础提示词", "1-3 个工具", "部署文档"]),
            ServicePackage("标准版", "¥12,000 - ¥30,000", "3-5 周", ["多工具调用", "记忆/日志", "多模型适配", "Web/Telegram/Discord 接入"]),
            ServicePackage("高级版", "¥50,000+", "6-12 周", ["企业级 Agent 平台", "权限控制", "可观测性", "成本优化", "安全审计"]),
        ],
        deliverables=["Agent 源码", "工具接口", "部署配置", "测试用例", "使用手册"],
        questions=["Agent 需要完成哪些具体任务？", "接入哪些渠道？", "是否需要访问内部系统/API？", "是否有安全和审计要求？"],
        risks=["LLM 输出存在不确定性，需要评估与防护", "接入内部系统需要明确权限边界", "API 成本需设置预算和限流"],
    ),
    "mcp": ProjectType(
        name="MCP 协议集成 / AI 工具化改造",
        keywords=["mcp", "claude desktop", "cursor", "工具", "协议", "erp", "crm", "数据库", "集成"],
        packages=[
            ServicePackage("基础版", "¥5,000 - ¥10,000", "1-2 周", ["1 个系统 MCP 封装", "3-5 个工具", "本地部署文档"]),
            ServicePackage("标准版", "¥15,000 - ¥30,000", "3-5 周", ["多系统工具集", "权限校验", "日志审计", "Claude/Cursor 集成"]),
            ServicePackage("高级版", "¥50,000+", "6-10 周", ["企业 MCP 网关", "统一鉴权", "工具市场", "监控告警", "私有化部署"]),
        ],
        deliverables=["MCP Server", "工具 schema", "接入文档", "演示用例", "安全配置说明"],
        questions=["需要封装哪些系统/API？", "工具是只读还是允许写入？", "谁可以使用这些工具？", "部署在本地还是服务器？"],
        risks=["写操作工具需要额外安全确认", "内部系统 API 文档质量影响周期", "需避免敏感数据外泄"],
    ),
}

DEFAULT_TYPE = PROJECT_TYPES["automation"]


def normalize(text: str) -> str:
    return re.sub(r"\s+", " ", text.strip().lower())


def detect_project_type(requirement: str) -> Tuple[ProjectType, List[str]]:
    text = normalize(requirement)
    scores = []
    for key, project in PROJECT_TYPES.items():
        matched = [kw for kw in project.keywords if kw.lower() in text]
        scores.append((len(matched), key, matched, project))
    scores.sort(reverse=True, key=lambda item: item[0])
    best_score, _, matched, project = scores[0]
    if best_score == 0:
        return DEFAULT_TYPE, []
    return project, matched


def pick_recommended_package(project: ProjectType, requirement: str) -> ServicePackage:
    text = normalize(requirement)
    complexity_words = ["多", "权限", "后台", "web", "部署", "api", "企业", "私有化", "监控", "告警", "数据库",
                        "提醒", "定时", "通知", "每天", "实时", "多个"]
    high_words = ["平台", "企业级", "私有化", "高并发", "多租户", "审计", "权限体系"]

    complexity = sum(1 for word in complexity_words if word in text)
    high = sum(1 for word in high_words if word in text)

    if high >= 2 or complexity >= 5:
        return project.packages[2]
    if complexity >= 2 or len(requirement) > 40:
        return project.packages[1]
    return project.packages[0]


def render_proposal(requirement: str) -> str:
    project, matched = detect_project_type(requirement)
    recommended = pick_recommended_package(project, requirement)

    packages_text = "\n".join(
        f"- {pkg.name}：{pkg.price}，{pkg.timeline}；包含：" + "、".join(pkg.scope)
        for pkg in project.packages
    )

    scope_items = '\n'.join('  - ' + item for item in recommended.scope)
    deliverable_items = '\n'.join('  - ' + item for item in project.deliverables)
    question_items = '\n'.join(f'  {i + 1}. {q}' for i, q in enumerate(project.questions))
    risk_items = '\n'.join('  - ' + risk for risk in project.risks)

    pitch = (
        f"你好，我看了你的需求，初步判断这是一个「{project.name}」项目。"
        f"我建议先做 {recommended.name}，预算大概在 {recommended.price}，周期约 {recommended.timeline}。"
        f"交付内容会包括：{'、'.join(recommended.scope)}。"
        f"开工前我需要再确认几个点：{'；'.join(project.questions[:3])}。"
        f"如果确认范围不变，我可以先给你出一版详细执行方案和里程碑。"
    )

    lines = [
        "# 项目报价与提案草案",
        "",
        "## 1. 需求理解",
        f"客户需求：{requirement}",
        "",
        f"初步判断项目类型：{project.name}",
        f"识别关键词：{', '.join(matched) if matched else '暂无明显关键词，按通用自动化项目评估'}",
        "",
        "## 2. 推荐方案",
        f"推荐档位：{recommended.name}",
        f"推荐报价：{recommended.price}",
        f"预计周期：{recommended.timeline}",
        "",
        "推荐范围：",
        scope_items,
        "",
        "## 3. 三档报价",
        packages_text,
        "",
        "## 4. 交付物",
        deliverable_items,
        "",
        "## 5. 开工前需要确认的问题",
        question_items,
        "",
        "## 6. 风险与边界",
        risk_items,
        "",
        "## 7. 可直接发给客户的话术",
        pitch,
    ]
    return '\n'.join(lines)


def main() -> None:
    parser = argparse.ArgumentParser(description="自由职业项目报价与提案生成器")
    parser.add_argument("requirement", help="客户需求描述")
    args = parser.parse_args()
    print(render_proposal(args.requirement))


if __name__ == "__main__":
    main()
