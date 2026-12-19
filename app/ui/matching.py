import json
import queue
import threading
import tkinter as tk
from tkinter import messagebox, ttk

from ..ai import AIError, analyze_match, format_report
from ..database import now_text
from .theme import COLORS
from .widgets import page_header, tree_with_scroll


class MatchingPage(ttk.Frame):
    def __init__(self, parent, app):
        super().__init__(parent)
        self.app = app
        self.job_options = {}
        self.resume_options = {}
        self.selected_report_id = None
        self.result_queue = queue.Queue()

        page_header(self, 'AI 匹配分析', '选择岗位和简历，生成匹配评分、能力缺口、简历修改建议、面试问题和行动清单。')

        control = ttk.Frame(self, style='Card.TFrame', padding=16)
        control.pack(fill='x', padx=24, pady=(0, 14))
        grid = ttk.Frame(control, style='Card.TFrame')
        grid.pack(fill='x')
        grid.columnconfigure(1, weight=1)
        grid.columnconfigure(3, weight=1)

        ttk.Label(grid, text='目标岗位').grid(row=0, column=0, sticky='w', padx=(0, 8))
        self.job_var = tk.StringVar()
        self.job_combo = ttk.Combobox(grid, textvariable=self.job_var, state='readonly')
        self.job_combo.grid(row=0, column=1, sticky='ew', padx=(0, 18))

        ttk.Label(grid, text='简历版本').grid(row=0, column=2, sticky='w', padx=(0, 8))
        self.resume_var = tk.StringVar()
        self.resume_combo = ttk.Combobox(grid, textvariable=self.resume_var, state='readonly')
        self.resume_combo.grid(row=0, column=3, sticky='ew')

        self.generate_button = ttk.Button(control, text='生成 AI 匹配报告', style='Primary.TButton', command=self.generate)
        self.generate_button.pack(anchor='w', pady=(14, 8))
        self.progress = ttk.Progressbar(control, mode='indeterminate')
        self.status_label = ttk.Label(control, text='', style='CardMuted.TLabel')
        self.status_label.pack(anchor='w')

        body = ttk.PanedWindow(self, orient='horizontal')
        body.pack(fill='both', expand=True, padx=24, pady=(0, 20))

        history_card = ttk.Frame(body, style='Card.TFrame', padding=16)
        body.add(history_card, weight=3)
        top = ttk.Frame(history_card, style='Card.TFrame')
        top.pack(fill='x')
        ttk.Label(top, text='历史报告', style='CardTitle.TLabel').pack(side='left')
        ttk.Button(top, text='删除', style='Danger.TButton', command=self.delete_report).pack(side='right')
        self.tree = tree_with_scroll(
            history_card,
            ('score', 'job', 'resume', 'time'),
            ('评分', '岗位', '简历', '生成时间'),
            heights=15,
        )
        self.tree.bind('<<TreeviewSelect>>', self.on_select)
        self.empty_label = ttk.Label(history_card, text='还没有匹配报告。选择岗位和简历后点击生成。', style='Empty.TLabel')

        report_card = ttk.Frame(body, style='Card.TFrame', padding=16)
        body.add(report_card, weight=5)
        ttk.Label(report_card, text='报告内容', style='CardTitle.TLabel').pack(anchor='w')
        text_frame = ttk.Frame(report_card, style='Card.TFrame')
        text_frame.pack(fill='both', expand=True, pady=(10, 0))
        self.report_text = tk.Text(
            text_frame, wrap='word', relief='solid', borderwidth=1,
            background='#fbfcff', padx=14, pady=12,
        )
        scrollbar = ttk.Scrollbar(text_frame, orient='vertical', command=self.report_text.yview)
        self.report_text.configure(yscrollcommand=scrollbar.set)
        self.report_text.pack(side='left', fill='both', expand=True)
        scrollbar.pack(side='right', fill='y')
        self.report_text.insert('1.0', '生成的报告会显示在这里，并自动保存到本地数据库。')
        self.report_text.configure(state='disabled')

    def refresh_options(self):
        jobs = self.app.db.conn.execute('SELECT id, company, title FROM jobs ORDER BY updated_at DESC').fetchall()
        resumes = self.app.db.conn.execute('SELECT id, name FROM resumes ORDER BY updated_at DESC').fetchall()
        self.job_options = {f'{j["company"]} · {j["title"]}': j['id'] for j in jobs}
        self.resume_options = {r['name']: r['id'] for r in resumes}
        self.job_combo['values'] = list(self.job_options.keys())
        self.resume_combo['values'] = list(self.resume_options.keys())
        if jobs and not self.job_var.get():
            self.job_var.set(next(iter(self.job_options)))
        if resumes and not self.resume_var.get():
            self.resume_var.set(next(iter(self.resume_options)))

    def refresh(self):
        self.refresh_options()
        self.tree.delete(*self.tree.get_children())
        rows = self.app.db.conn.execute(
            '''SELECT m.id, m.score, m.created_at, j.company, j.title, r.name
               FROM match_reports m
               JOIN jobs j ON j.id = m.job_id
               JOIN resumes r ON r.id = m.resume_id
               ORDER BY m.created_at DESC'''
        ).fetchall()
        for row in rows:
            self.tree.insert(
                '', 'end', iid=str(row['id']),
                values=(row['score'], f'{row["company"]} · {row["title"]}', row['name'], row['created_at']),
            )
        if rows:
            self.empty_label.pack_forget()
        else:
            self.empty_label.pack(anchor='w', pady=18)

    def set_report_text(self, text):
        self.report_text.configure(state='normal')
        self.report_text.delete('1.0', 'end')
        self.report_text.insert('1.0', text)
        self.report_text.configure(state='disabled')

    def generate(self):
        job_id = self.job_options.get(self.job_var.get())
        resume_id = self.resume_options.get(self.resume_var.get())
        if not job_id or not resume_id:
            messagebox.showwarning('缺少输入', '请先确保至少有一个岗位和一份简历。')
            return
        job = self.app.db.conn.execute('SELECT * FROM jobs WHERE id=?', (job_id,)).fetchone()
        resume = self.app.db.conn.execute('SELECT * FROM resumes WHERE id=?', (resume_id,)).fetchone()
        if not job or not resume:
            messagebox.showerror('数据不存在', '所选岗位或简历已被删除，请重新选择。')
            return

        self.generate_button.configure(state='disabled')
        self.progress.start(12)
        self.status_label.config(text='AI 正在分析 JD 与简历，请稍候……', foreground=COLORS['primary'])
        self.set_report_text('正在生成报告。若网络或模型服务异常，已选择的岗位和简历不会丢失。')

        config = self.app.config.copy()
        thread = threading.Thread(
            target=self._worker,
            args=(config, dict(job), dict(resume)),
            daemon=True,
        )
        thread.start()
        self.after(120, self.poll_result)

    def _worker(self, config, job, resume):
        try:
            report = analyze_match(config, job, resume)
            self.result_queue.put(('ok', report))
        except AIError as exc:
            self.result_queue.put(('error', str(exc)))
        except Exception as exc:
            self.result_queue.put(('error', f'发生未预期错误：{exc}'))

    def poll_result(self):
        try:
            kind, payload = self.result_queue.get_nowait()
        except queue.Empty:
            if str(self.progress.cget('mode')) == 'indeterminate':
                self.after(120, self.poll_result)
            return

        self.progress.stop()
        self.generate_button.configure(state='normal')
        if kind == 'error':
            self.status_label.config(text='生成失败，可修改设置后重试。', foreground=COLORS['danger'])
            self.set_report_text('报告未生成。请根据错误提示检查 AI 服务配置，然后重新点击“生成 AI 匹配报告”。')
            messagebox.showerror('AI 生成失败', payload)
            return

        self.save_report(payload)
        self.status_label.config(text='报告已生成并保存。', foreground=COLORS['success'])

    def save_report(self, report):
        job_id = self.job_options.get(self.job_var.get())
        resume_id = self.resume_options.get(self.resume_var.get())
        ts = now_text()
        cur = self.app.db.conn.execute(
            '''INSERT INTO match_reports
               (job_id, resume_id, score, summary, strengths, gaps, suggestions,
                interview_questions, action_plan, raw_response, created_at)
               VALUES (?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?)''',
            (
                job_id, resume_id, report['score'], report['summary'],
                json.dumps(report['strengths'], ensure_ascii=False),
                json.dumps(report['gaps'], ensure_ascii=False),
                json.dumps(report['suggestions'], ensure_ascii=False),
                json.dumps(report['interview_questions'], ensure_ascii=False),
                json.dumps(report['action_plan'], ensure_ascii=False),
                report['raw_response'], ts,
            ),
        )
        self.app.db.conn.commit()
        self.selected_report_id = cur.lastrowid
        self.set_report_text(format_report(report))
        self.refresh()
        report_iid = str(self.selected_report_id)
        if self.tree.exists(report_iid):
            self.tree.selection_set(report_iid)
            self.tree.see(report_iid)

    def on_select(self, _event=None):
        selection = self.tree.selection()
        if not selection:
            return
        report_id = int(selection[0])
        row = self.app.db.conn.execute('SELECT * FROM match_reports WHERE id=?', (report_id,)).fetchone()
        if not row:
            return
        self.selected_report_id = report_id

        def load_json(field):
            try:
                return json.loads(row[field])
            except (json.JSONDecodeError, TypeError):
                return []

        report = {
            'score': row['score'],
            'summary': row['summary'],
            'strengths': load_json('strengths'),
            'gaps': load_json('gaps'),
            'suggestions': load_json('suggestions'),
            'interview_questions': load_json('interview_questions'),
            'action_plan': load_json('action_plan'),
        }
        self.set_report_text(format_report(report))
        self.status_label.config(text=f'报告生成时间：{row["created_at"]}', foreground=COLORS['muted'])

    def delete_report(self):
        selection = self.tree.selection()
        if not selection:
            messagebox.showinfo('未选择报告', '请先选择要删除的历史报告。')
            return
        if not messagebox.askyesno('确认删除', '确定删除这份匹配报告吗？'):
            return
        self.app.db.conn.execute('DELETE FROM match_reports WHERE id=?', (int(selection[0]),))
        self.app.db.conn.commit()
        self.selected_report_id = None
        self.refresh()
        self.set_report_text('报告已删除。')
