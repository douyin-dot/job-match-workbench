from tkinter import ttk

from .theme import COLORS
from .widgets import card, page_header


class DashboardPage(ttk.Frame):
    def __init__(self, parent, app):
        super().__init__(parent)
        self.app = app
        page_header(self, '求职准备总览', '集中查看岗位、简历、AI 匹配报告和最近的投递行动。')
        self.metric_wrap = ttk.Frame(self)
        self.metric_wrap.pack(fill='x', padx=24)
        self.bottom_wrap = ttk.Frame(self)
        self.bottom_wrap.pack(fill='both', expand=True, padx=24, pady=18)

    def refresh(self):
        for child in self.metric_wrap.winfo_children():
            child.destroy()
        for child in self.bottom_wrap.winfo_children():
            child.destroy()

        db = self.app.db
        jobs = db.conn.execute('SELECT COUNT(*) FROM jobs').fetchone()[0]
        resumes = db.conn.execute('SELECT COUNT(*) FROM resumes').fetchone()[0]
        reports = db.conn.execute('SELECT COUNT(*) FROM match_reports').fetchone()[0]
        active = db.conn.execute(
            "SELECT COUNT(*) FROM applications WHERE status NOT IN ('已拒绝', '已结束')"
        ).fetchone()[0]
        metrics = [
            ('收藏岗位', jobs, '先录入完整 JD，AI 分析才有依据'),
            ('简历版本', resumes, '按求职方向保存不同简历'),
            ('匹配报告', reports, '报告可回看、可用于修改简历'),
            ('进行中投递', active, '记录下一步动作，避免遗漏'),
        ]
        for index, (label, value, hint) in enumerate(metrics):
            box = card(self.metric_wrap)
            box.grid(row=0, column=index, sticky='nsew', padx=(0 if index == 0 else 12, 0))
            self.metric_wrap.columnconfigure(index, weight=1)
            ttk.Label(box, text=label, style='CardMuted.TLabel').pack(anchor='w')
            ttk.Label(box, text=str(value), style='Metric.TLabel').pack(anchor='w', pady=(8, 4))
            ttk.Label(box, text=hint, style='CardMuted.TLabel', wraplength=210).pack(anchor='w')

        left = card(self.bottom_wrap)
        left.pack(side='left', fill='both', expand=True, padx=(0, 12))
        ttk.Label(left, text='最近投递行动', style='CardTitle.TLabel').pack(anchor='w')
        rows = db.conn.execute(
            '''SELECT a.next_date, a.next_action, a.status, j.company, j.title
               FROM applications a JOIN jobs j ON j.id = a.job_id
               WHERE a.next_action != ''
               ORDER BY CASE WHEN a.next_date = '' THEN 1 ELSE 0 END, a.next_date
               LIMIT 8'''
        ).fetchall()
        if not rows:
            ttk.Label(
                left,
                text='还没有下一步行动。到“投递记录”页添加跟进计划，例如三天后询问进度或准备面试。',
                style='Empty.TLabel',
                wraplength=520,
            ).pack(anchor='w', pady=20)
        else:
            for row in rows:
                item = ttk.Frame(left)
                item.pack(fill='x', pady=8)
                date_text = row['next_date'] or '未设日期'
                ttk.Label(item, text=date_text, width=12, foreground=COLORS['primary']).pack(side='left')
                text = f"{row['company']} · {row['title']}｜{row['next_action']}"
                ttk.Label(item, text=text, wraplength=520).pack(side='left', fill='x', expand=True)

        right = card(self.bottom_wrap)
        right.pack(side='left', fill='both', expand=True)
        ttk.Label(right, text='推荐使用顺序', style='CardTitle.TLabel').pack(anchor='w')
        steps = [
            '1. 在“岗位管理”中粘贴完整 JD。',
            '2. 在“简历管理”中保存对应方向的简历。',
            '3. 在“AI 匹配”中生成评分、缺口和修改建议。',
            '4. 按建议修改简历，并在“投递记录”中安排跟进。',
        ]
        for step in steps:
            ttk.Label(right, text=step, wraplength=420).pack(anchor='w', pady=8)
        if not self.app.config.get('api_key') and 'localhost' not in self.app.config.get('base_url', ''):
            warn = ttk.Label(
                right,
                text='提示：尚未配置 AI 服务。首次使用前请到“设置”页填写接口地址、模型和 API Key。',
                foreground=COLORS['warning'],
                wraplength=420,
            )
            warn.pack(anchor='w', pady=(16, 0))
