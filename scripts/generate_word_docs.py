from pathlib import Path

from docx import Document
from docx.enum.section import WD_SECTION
from docx.enum.table import WD_CELL_VERTICAL_ALIGNMENT, WD_TABLE_ALIGNMENT
from docx.enum.text import WD_ALIGN_PARAGRAPH
from docx.oxml import OxmlElement
from docx.oxml.ns import qn
from docx.shared import Cm, Pt, RGBColor

OUT_DIR = Path(__file__).resolve().parents[1] / 'docs'
SCREENSHOT_DIR = OUT_DIR / 'screenshots'
OUT_DIR.mkdir(parents=True, exist_ok=True)


def set_run_font(run, east='宋体', west='Times New Roman', size=12, bold=False, color=(0, 0, 0)):
    run.font.name = west
    run._element.rPr.rFonts.set(qn('w:eastAsia'), east)
    run.font.size = Pt(size)
    run.font.bold = bold
    run.font.color.rgb = RGBColor(*color)


def configure_document(doc):
    section = doc.sections[0]
    section.page_width = Cm(21)
    section.page_height = Cm(29.7)
    section.top_margin = Cm(2.5)
    section.bottom_margin = Cm(2.5)
    section.left_margin = Cm(2.5)
    section.right_margin = Cm(2.5)

    normal = doc.styles['Normal']
    normal.font.name = 'Times New Roman'
    normal._element.rPr.rFonts.set(qn('w:eastAsia'), '宋体')
    normal.font.size = Pt(12)
    normal.paragraph_format.line_spacing = 1.5
    normal.paragraph_format.space_before = Pt(0)
    normal.paragraph_format.space_after = Pt(0)

    for name, size in [('Heading 1', 16), ('Heading 2', 14), ('Heading 3', 12)]:
        style = doc.styles[name]
        style.font.name = 'Times New Roman'
        style._element.rPr.rFonts.set(qn('w:eastAsia'), '黑体')
        style.font.size = Pt(size)
        style.font.bold = True
        style.font.color.rgb = RGBColor(0, 0, 0)
        style.paragraph_format.space_before = Pt(10 if size > 12 else 8)
        style.paragraph_format.space_after = Pt(5 if size > 12 else 4)

    add_page_number(section)


def add_page_number(section):
    footer = section.footer
    paragraph = footer.paragraphs[0]
    paragraph.alignment = WD_ALIGN_PARAGRAPH.CENTER
    run = paragraph.add_run()
    fld_char1 = OxmlElement('w:fldChar')
    fld_char1.set(qn('w:fldCharType'), 'begin')
    instr_text = OxmlElement('w:instrText')
    instr_text.set(qn('xml:space'), 'preserve')
    instr_text.text = 'PAGE'
    fld_char2 = OxmlElement('w:fldChar')
    fld_char2.set(qn('w:fldCharType'), 'end')
    run._r.append(fld_char1)
    run._r.append(instr_text)
    run._r.append(fld_char2)
    set_run_font(run, size=10.5)


def add_title(doc, text, subtitle=None):
    p = doc.add_paragraph()
    p.alignment = WD_ALIGN_PARAGRAPH.CENTER
    p.paragraph_format.space_after = Pt(12)
    run = p.add_run(text)
    set_run_font(run, east='黑体', size=18, bold=True)
    if subtitle:
        sp = doc.add_paragraph()
        sp.alignment = WD_ALIGN_PARAGRAPH.CENTER
        sp.paragraph_format.space_after = Pt(14)
        sr = sp.add_run(subtitle)
        set_run_font(sr, east='楷体', size=12)


def add_h1(doc, text):
    return doc.add_heading(text, level=1)


def add_h2(doc, text):
    return doc.add_heading(text, level=2)


def add_body(doc, text, indent=True):
    p = doc.add_paragraph()
    p.alignment = WD_ALIGN_PARAGRAPH.JUSTIFY
    if indent:
        p.paragraph_format.first_line_indent = Pt(24)
    p.paragraph_format.line_spacing = 1.5
    p.paragraph_format.space_after = Pt(4)
    run = p.add_run(text)
    set_run_font(run, size=12)
    return p


def shade_cell(cell, fill='F2F2F2'):
    tc_pr = cell._tc.get_or_add_tcPr()
    shd = OxmlElement('w:shd')
    shd.set(qn('w:fill'), fill)
    tc_pr.append(shd)


def set_cell_text(cell, text, bold=False, header=False):
    cell.vertical_alignment = WD_CELL_VERTICAL_ALIGNMENT.CENTER
    cell.text = ''
    p = cell.paragraphs[0]
    p.paragraph_format.line_spacing = 1.0
    p.paragraph_format.space_after = Pt(2)
    p.paragraph_format.space_before = Pt(2)
    p.paragraph_format.first_line_indent = Pt(0)
    if header:
        p.alignment = WD_ALIGN_PARAGRAPH.CENTER
    run = p.add_run(str(text))
    set_run_font(run, size=10.5, bold=bold or header)
    if header:
        shade_cell(cell)


def set_row_cant_split(row):
    tr_pr = row._tr.get_or_add_trPr()
    cant_split = OxmlElement('w:cantSplit')
    tr_pr.append(cant_split)


def set_header_repeat(row):
    tr_pr = row._tr.get_or_add_trPr()
    tbl_header = OxmlElement('w:tblHeader')
    tbl_header.set(qn('w:val'), 'true')
    tr_pr.append(tbl_header)


def add_table(doc, headers, rows, widths=None):
    table = doc.add_table(rows=1, cols=len(headers))
    table.style = 'Table Grid'
    table.alignment = WD_TABLE_ALIGNMENT.CENTER
    table.autofit = True
    hdr = table.rows[0]
    set_header_repeat(hdr)
    set_row_cant_split(hdr)
    for i, header in enumerate(headers):
        set_cell_text(hdr.cells[i], header, header=True)
    for row_data in rows:
        row = table.add_row()
        set_row_cant_split(row)
        for i, value in enumerate(row_data):
            set_cell_text(row.cells[i], value)
    if widths:
        for col, width in enumerate(widths):
            for row in table.rows:
                row.cells[col].width = Cm(width)
    doc.add_paragraph().paragraph_format.space_after = Pt(2)
    return table


def add_placeholder(doc, text):
    table = doc.add_table(rows=1, cols=1)
    table.style = 'Table Grid'
    cell = table.rows[0].cells[0]
    cell.height = Cm(3.2)
    set_cell_text(cell, text)
    shade_cell(cell, 'FAFAFA')
    doc.add_paragraph()


def add_screenshot(doc, filename, caption, placeholder_text):
    image_path = SCREENSHOT_DIR / filename
    if not image_path.exists():
        add_placeholder(doc, placeholder_text)
        return
    paragraph = doc.add_paragraph()
    paragraph.alignment = WD_ALIGN_PARAGRAPH.CENTER
    paragraph.paragraph_format.first_line_indent = Pt(0)
    run = paragraph.add_run()
    run.add_picture(str(image_path), width=Cm(15.2))
    caption_paragraph = doc.add_paragraph()
    caption_paragraph.alignment = WD_ALIGN_PARAGRAPH.CENTER
    caption_paragraph.paragraph_format.first_line_indent = Pt(0)
    caption_run = caption_paragraph.add_run(caption)
    set_run_font(caption_run, size=10.5)


def build_main_doc():
    doc = Document()
    configure_document(doc)
    add_title(doc, '《数智编程技术基础及应用》个人标志性成果作品说明', '数智求职匹配工作台')

    info_rows = [
        ['姓名', '丁岳', '作品形态', 'Windows 桌面应用'],
        ['专业', '数字经济', '技术栈', 'Python、Tkinter、SQLite、OpenAI 兼容接口'],
        ['学号', '1025007542', '文档版本', 'V1.0（提交前需补充真实链接与截图）'],
    ]
    add_table(doc, ['项目', '内容', '项目', '内容'], info_rows, [2.2, 5.8, 2.2, 5.8])

    add_h1(doc, '一、问题与用户')
    add_body(doc, '本作品面向正在准备实习和校招的数字经济、经管类学生。目标用户通常同时面对课程作业、竞赛项目、实习信息和岗位投递，岗位 JD 分散在招聘网站、聊天记录和表格中，简历也会按数据分析、运营、风控等方向形成多个版本。')
    add_body(doc, '现有处理方式主要依赖备忘录、微信收藏、Excel 投递表和通用 AI 对话。岗位要求与个人经历之间的匹配判断需要反复复制粘贴，AI 给出的建议无法与具体岗位、简历版本和投递状态一起沉淀；投递之后的跟进日期、下一步动作也容易遗漏。')
    add_body(doc, '作品围绕三个具体用户故事展开：第一，学生粘贴目标岗位 JD，选择对应简历并获得匹配评分、能力缺口和修改建议；第二，学生根据建议调整简历，把岗位状态更新为已投递并设置跟进动作；第三，学生在总览页查看临近跟进事项，并在历史报告中比较不同岗位暴露的共同能力缺口。')

    add_h1(doc, '二、设计内容')
    add_h2(doc, '（一）需求说明')
    add_body(doc, '核心用户不是泛化的“所有大学生”，而是有连续投递行为、需要管理多版本简历和岗位 JD 的高年级学生。应用解决的关键时刻是：看到匹配岗位后需要快速判断简历差距，投递后需要记录跟进动作，再次打开时需要看到历史数据和待办。')
    add_h2(doc, '（二）范围界定')
    add_table(doc, ['本期做', '本期不做'], [
        ['岗位 JD、简历版本、投递记录的本地增删改查', '不自动抓取招聘网站或模拟登录招聘平台'],
        ['AI 匹配报告生成、解析、保存和历史查看', '不做云端账号体系、多人协作和跨设备同步'],
        ['总览统计、跟进日期、空状态和错误提示', '不做自动投递、自动发邮件或在线简历排版'],
        ['SQLite 持久化、示例数据、打包脚本和运行说明', '不宣称已经完成大规模真实用户试用'],
    ], [7.5, 7.5])

    add_h2(doc, '（三）功能结构')
    add_body(doc, '应用由总览、岗位管理、简历管理、AI 匹配、投递记录和模型设置六个界面组成。岗位和简历是 AI 分析的输入，匹配报告是核心处理结果，投递记录把分析结果延伸到后续行动，总览页汇总关键数量和跟进事项。')
    add_table(doc, ['模块', '主要功能', '输入与输出'], [
        ['总览', '数量卡片、最近行动、使用顺序、配置提醒', '读取各表数据并展示汇总信息'],
        ['岗位管理', '岗位新增、编辑、删除、状态维护、JD 保存', '输入岗位信息，输出岗位列表和详情'],
        ['简历管理', '多版本简历新增、编辑、删除', '输入简历正文，输出可用于匹配的简历版本'],
        ['AI 匹配', '选择岗位和简历，生成并保存结构化报告', '输入 JD 与简历，输出评分、缺口、建议和面试题'],
        ['投递记录', '投递状态、渠道、跟进日期、下一步动作', '输入投递过程，输出跟进列表'],
        ['设置', '模型地址、Key、模型名、超时和连接测试', '输入本机配置，输出可用的模型连接状态'],
    ], [2.4, 6.4, 6.2])

    add_h2(doc, '（四）界面与导航')
    add_body(doc, '主窗口采用左侧导航和右侧内容区结构，六个功能页面通过侧边按钮切换。配色以深蓝侧边栏、浅灰背景和蓝色主按钮为主，表格、表单、卡片和提示文字使用统一字号与间距。')
    add_body(doc, '空状态覆盖无岗位、无简历、无报告和无投递行动四种情况；错误提示覆盖必填项缺失、日期格式错误、未配置模型、网络失败、请求超时、HTTP 错误和模型 JSON 解析失败。AI 请求期间显示进度条并禁用生成按钮，避免重复提交。')
    screenshots = [
        ('01-总览页.png', '图1 总览页与最近投递行动'),
        ('02-岗位管理.png', '图2 岗位管理与 JD 编辑界面'),
        ('03-简历管理.png', '图3 简历版本管理界面'),
        ('04-AI匹配.png', '图4 AI 匹配分析界面'),
        ('05-投递记录.png', '图5 投递记录与跟进界面'),
        ('06-设置页.png', '图6 模型服务与数据设置界面'),
    ]
    for filename, caption in screenshots:
        add_screenshot(doc, filename, caption, '【提交前替换】此处插入对应页面的真实运行截图。')

    add_h2(doc, '（五）数据设计')
    add_table(doc, ['数据表', '主要字段', '关系与用途'], [
        ['jobs 岗位表', 'id、company、title、location、salary、status、jd_text、时间字段', '保存岗位 JD 和投递状态，是匹配分析的岗位输入。'],
        ['resumes 简历表', 'id、name、target_direction、content、时间字段', '保存不同方向的简历正文，是匹配分析的简历输入。'],
        ['match_reports 报告表', 'id、job_id、resume_id、score、summary、strengths、gaps、suggestions、interview_questions、action_plan、raw_response、created_at', '保存 AI 结构化结果和原始返回，关联岗位与简历。'],
        ['applications 投递表', 'id、job_id、applied_date、status、channel、next_action、next_date、notes、时间字段', '保存投递过程和后续跟进安排，关联岗位表。'],
    ], [2.6, 7.4, 5.0])
    add_body(doc, '岗位表与报告表、投递表为一对多关系，简历表与报告表为一对多关系。删除岗位或简历时，对应报告通过外键级联删除；删除操作前界面会再次确认。')

    add_h2(doc, '（六）AI 流程设计')
    add_body(doc, '用户在 AI 匹配页选择岗位和简历后，代码先检查数据是否存在，再把岗位 JD、简历正文和系统提示词发送到兼容 OpenAI Chat Completions 协议的模型接口。模型被要求只返回包含评分、总体判断、优势、缺口、修改建议、面试问题和行动计划的 JSON。')
    add_body(doc, '程序收到响应后提取 JSON、补齐缺失字段、转换数组并写入 match_reports 表。若网络、鉴权、超时或解析失败，页面显示具体错误类别，保留用户选择，允许修正配置后重试。模型只负责文本分析，不能直接修改数据库或执行本机操作。2026 年 12 月 19 日已使用硅基流动 GLM-4-9B 完成真实请求，示例报告评分为 85 分，并修复报告入库后列表选中顺序导致的界面渲染问题。')

    add_h2(doc, '（七）技术选型')
    add_table(doc, ['技术或工具', '用途', '选择理由'], [
        ['Python 3.10', '业务逻辑和界面开发', '本机已有稳定运行环境，适合快速完成桌面应用。'],
        ['Tkinter/ttk', '桌面窗口、表单、表格和导航', 'Python 标准库自带，减少第三方依赖，便于演示和打包。'],
        ['SQLite', '本地数据库', '无需单独安装数据库服务，满足至少三张表和持久化要求。'],
        ['urllib', '调用模型接口', '标准库即可完成 HTTP POST 请求，降低依赖复杂度。'],
        ['PyInstaller', '打包 EXE', '可将项目打包为 Windows 可执行程序，便于复制到其他电脑。'],
    ], [3.0, 4.5, 7.5])
    add_body(doc, '备选方案包括 PySide6、Electron 和 Web 应用。PySide6 控件更丰富但依赖体积更大；Electron 更适合熟悉前端技术的团队；Web 形态与本次“可安装桌面应用、使用本地数据库”的提交要求不完全一致，因此最终选择当前轻量桌面方案。')

    add_h2(doc, '（八）迭代计划')
    add_table(doc, ['轮次', '目标', '主要产出'], [
        ['第一轮', '完成数据底座和基础业务页面', '四张表、示例数据、导航、岗位和简历 CRUD。'],
        ['第二轮', '打通 AI 匹配核心流程', '模型请求、JSON 解析、报告保存、加载与失败提示。'],
        ['第三轮', '形成投递闭环并整理交付', '投递记录、总览、空状态、打包脚本、说明文档和演示脚本。'],
    ], [2.0, 5.5, 7.5])

    add_h1(doc, '三、方案与功能')
    add_body(doc, '最终应用形成“岗位录入—简历选择—AI 诊断—报告保存—投递跟进—总览复查”的完整流程。岗位和简历支持新增、编辑、删除；匹配报告支持历史查看和删除；投递记录支持状态更新和跟进日期维护。首次启动自动写入示例数据，用户可直接浏览结构，也可以删除示例后录入本人数据。')
    add_screenshot(doc, '07-AI真实匹配报告.png', '图7 真实 AI 匹配报告生成页面', '【提交前替换】此处插入 AI 报告详情截图。')

    add_h1(doc, '四、安装与运行')
    add_body(doc, '开发环境为 Windows 10/11 和 Python 3.10 及以上版本。在项目根目录双击 run.bat，或执行 python -m app 即可启动。数据库与配置文件位于 %APPDATA%\\JobMatchWorkbench 目录。')
    add_body(doc, '打包时执行 scripts/build_exe.ps1，脚本会安装 PyInstaller 并生成 dist 目录下的 Windows 程序。若在其他电脑运行，可复制整个打包输出文件夹。已知限制包括：需要用户自行配置可用模型服务；暂不支持招聘网站自动抓取、云端同步和多用户协作；尚未进行大规模真实用户试用。')

    add_h1(doc, '五、源码与视频')
    add_table(doc, ['提交物', '链接或位置', '提交前状态'], [
        ['GitHub 源码仓库', 'https://github.com/douyin-dot/job-match-workbench', '源码已推送，并在真实联调后补充缺陷修复和文档更新提交。'],
        ['演示视频', '待上传至网盘或课程平台后替换链接', '需本人录制并出声讲解，时长不超过 3 分钟。'],
        ['安装包', 'dist/数智求职匹配工作台/', '需在 Windows 本机执行打包脚本并验证 EXE。'],
    ], [3.2, 7.0, 4.8])

    add_h1(doc, '六、工具说明')
    add_table(doc, ['类别', '工具或服务', '用途'], [
        ['开发语言', 'Python 3.10', '实现界面、数据库、网络请求和业务逻辑。'],
        ['界面框架', 'Tkinter/ttk', '构建桌面窗口、导航、表单、表格和状态提示。'],
        ['数据库', 'SQLite', '保存岗位、简历、报告和投递记录。'],
        ['AI 服务', 'OpenAI 兼容 Chat Completions 接口', '生成岗位与简历匹配分析；可使用硅基流动、DeepSeek、兼容网关或本地 Ollama。'],
        ['AI 编程工具', '豆包 AI 编程助手', '辅助生成代码框架、文档初稿和排查变量类型问题。'],
        ['打包工具', 'PyInstaller', '生成 Windows EXE 或可分发文件夹。'],
    ], [2.6, 4.4, 8.0])

    add_h1(doc, '七、AI 使用说明')
    add_body(doc, 'AI 编程助手主要用于需求梳理、代码框架生成、SQL 表结构设计、提示词初稿、异常分支建议和文档整理。应用内的 AI 能力用于根据岗位 JD 和简历生成结构化匹配报告，属于产品核心功能，而不是页面中的装饰性介绍。')
    add_body(doc, '提交者需要在提交前逐文件阅读源码，替换示例简历，配置本人的模型服务，记录本人对提示词、界面文案、字段或业务规则的修改，并完成真实运行和异常测试。未实际验证的模型结果、用户反馈和 Git 历史不应写成已经完成。')

    add_h1(doc, '八、迭代过程')
    add_h2(doc, '第一轮：数据底座与基础 CRUD')
    add_body(doc, '第一轮建立四张数据表、外键关系、示例数据和侧边导航，完成岗位与简历管理。实现中把长文本字段放入滚动文本框，并在删除岗位或简历时明确提示关联报告将被级联删除。')
    add_h2(doc, '第二轮：AI 匹配与异常处理')
    add_body(doc, '第二轮完成模型请求、结构化提示词、JSON 兼容解析、报告入库和历史查看。界面使用后台线程和进度条避免请求期间卡死，并针对未配置 Key、网络错误、超时和返回格式异常提供提示。页面冒烟测试中发现 StringVar 被错误挂载到 ttk 模块，已修正为 tk.StringVar。')
    add_h2(doc, '第三轮：投递闭环与交付整理')
    add_body(doc, '第三轮增加投递记录、总览统计、跟进日期、空状态文案、运行脚本、打包脚本和课程文档。原计划中的统计图和多模态输入未纳入本期完成范围，已在已知限制和后续计划中说明，避免把未完成功能标记为已完成。')

    add_h1(doc, '九、完成度对照表')
    add_table(doc, ['模块', '功能', '状态', '说明'], [
        ['数据库', '四张表、外键、示例数据和持久化', '已完成', '数据库位于本机 APPDATA 目录，重启后数据保留。'],
        ['总览', '数量统计和最近行动', '已完成', '无跟进事项时显示引导文案。'],
        ['岗位管理', '岗位增删改查和状态维护', '已完成', '必填项缺失时弹出提示。'],
        ['简历管理', '多版本简历增删改查', '已完成', '支持长文本编辑和删除确认。'],
        ['AI 匹配', '报告生成、解析、保存和查看', '已完成真实 API 联调', '2026-12-19 使用硅基流动 GLM-4-9B 生成 85 分报告并入库。'],
        ['异常处理', '网络、Key、超时、JSON 和空数据提示', '代码完成，待录屏验证', '演示视频中应展示一次失败场景。'],
        ['投递记录', '投递状态、跟进日期和备注', '已完成', '日期格式错误时阻止保存并提示。'],
        ['安装包', 'PyInstaller 打包脚本', '脚本完成，EXE 待构建', '需在本机执行脚本并复制到其他设备验证。'],
        ['源码仓库', 'Git 提交和 GitHub 推送', '已完成首次推送', '远程仓库为 douyin-dot/job-match-workbench，后续按真实修改继续提交。'],
        ['演示视频', '三分钟以内本人讲解视频', '待录制', '可使用已提供的分镜脚本。'],
    ], [2.2, 4.0, 2.8, 6.0])

    add_h1(doc, '十、复盘')
    add_body(doc, '通过本作品，开发重点从单个页面功能转向完整数据闭环：一个功能不仅要能新增，还要能编辑、删除、查询、提示异常并在重启后保留。AI 功能也不能停留在“调用一次接口”，而需要设计输入上下文、输出结构、保存方式、失败分支和历史复用。')
    add_body(doc, '当前版本仍有两项不足：一是没有真实同学试用反馈；二是本人讲解演示视频尚未录制。真实模型端到端联调已于 2026 年 12 月 19 日完成，GitHub 仓库也已完成首次推送并补充联调修复提交。后续可增加投递趋势图、岗位 JD 关键词提取、简历文件导入、面试复盘记录和本地模型选项，并在真实使用后根据反馈调整字段和页面流程。')

    doc.save(OUT_DIR / '作品说明文档.docx')


def build_one_page_doc():
    doc = Document()
    configure_document(doc)
    add_title(doc, '选题与设计一页纸', '数智求职匹配工作台')
    rows = [
        ['作品名称', '数智求职匹配工作台'],
        ['一句话介绍', '为有实习和校招投递需求的学生提供岗位管理、简历匹配分析、报告沉淀和投递跟进的本地桌面应用。'],
        ['形态', 'Windows 桌面应用；Python + Tkinter + SQLite，可使用 PyInstaller 打包。'],
        ['目标用户与痛点', '同时处理多岗位 JD、多版本简历和投递跟进的数字经济、经管类学生；资料分散、AI 建议难沉淀、跟进易遗漏。'],
        ['核心场景', '录入 JD 并生成匹配建议；按建议修改简历并更新投递状态；查看跟进事项和历史报告。'],
        ['范围界定', '做岗位、简历、AI 报告、投递记录、总览和设置；不做招聘网站抓取、自动投递、云端同步和多人协作。'],
        ['功能模块', '总览、岗位管理、简历管理、AI 匹配、投递记录、模型设置。'],
        ['界面与提示', '六个界面；空状态覆盖无岗位、简历、报告和投递记录；错误提示覆盖必填、日期、网络、Key、超时和 JSON 异常。'],
        ['数据设计', 'jobs、resumes、match_reports、applications 四张表，岗位和简历分别与报告形成一对多关系。'],
        ['AI 流程', '选择岗位和简历，代码校验后请求模型，模型输出结构化 JSON，程序解析入库；失败时提示并保留输入。'],
        ['控制权说明', '代码控制校验、存储、线程、超时和异常；模型只生成分析文本；用户控制保存、删除、修改和投递。'],
        ['技术选型', 'Python 3.10、Tkinter、SQLite、urllib、PyInstaller；依赖少、易演示、可本地持久化。'],
        ['风险与应对', '接口异常通过超时和重试处理；输出不规范通过 JSON 提取和字段兜底处理；隐私通过本机存储和 Key 本地保存处理。'],
        ['迭代计划', '第一轮完成数据与 CRUD；第二轮完成 AI 匹配和异常处理；第三轮完成投递闭环、文档和打包。'],
        ['与阶段作业区别', '具备多页面、四张表、完整 CRUD、AI 核心流程、异常分支、示例数据、打包说明和三轮迭代设计。'],
    ]
    add_table(doc, ['栏目', '填写内容'], rows, [3.2, 11.8])
    doc.save(OUT_DIR / '选题与设计一页纸.docx')


if __name__ == '__main__':
    build_main_doc()
    build_one_page_doc()
    print(OUT_DIR)
