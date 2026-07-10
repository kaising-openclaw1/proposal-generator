from proposal_generator import detect_project_type, pick_recommended_package, render_proposal


def test_detect_scraping():
    project, matched = detect_project_type("帮我抓取竞品价格并每天提醒")
    assert "数据采集" in project.name
    assert "价格" in matched


def test_detect_rag():
    project, matched = detect_project_type("搭建企业 PDF 文档知识库问答")
    assert "知识库" in project.name
    assert "pdf" in matched


def test_recommend_standard_for_scheduled_alert():
    project, _ = detect_project_type("自动抓取竞品价格并每天微信提醒")
    package = pick_recommended_package(project, "自动抓取竞品价格并每天微信提醒")
    assert package.name == "标准版"


def test_render_contains_pitch():
    output = render_proposal("做一个 AI 客服机器人")
    assert "可直接发给客户的话术" in output
    assert "AI Agent" in output
