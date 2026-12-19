import tkinter as tk
from tkinter import messagebox, ttk

from ..database import now_text
from .widgets import card, clear_frame, get_text, labeled_combo, labeled_entry, labeled_text, page_header, set_text, tree_with_scroll

JOB_STATUSES = ['收藏', '待投递', '已投递', '笔试', '面试', 'Offer', '已拒绝']


class JobsPage(ttk.Frame):
    def __init__(self, parent, app):
        super().__init__(parent)
        self.app = app
        self.selected_id = None
        page_header(self, '岗位管理', '保存岗位 JD、薪资、地点和投递状态。完整 JD 是 AI 匹配分析的输入基础。')
        body = ttk.PanedWindow(self, orient='horizontal')
        body.pack(fill='both', expand=True, padx=24, pady=(0, 20))

        list_card = card(body)
        body.add(list_card, weight=3)
        top = ttk.Frame(list_card, style='Card.TFrame')
        top.pack(fill='x')
        ttk.Label(top, text='岗位列表', style='CardTitle.TLabel').pack(side='left')
        ttk.Button(top, text='新建', command=self.clear_form).pack(side='right')
        self.tree = tree_with_scroll(
            list_card,
            ('company', 'title', 'status', 'location', 'updated'),
            ('公司', '岗位', '状态', '地点', '更新时间'),
            heights=16,
        )
        self.tree.bind('<<TreeviewSelect>>', self.on_select)
        self.empty_label = ttk.Label(list_card, text='还没有岗位。点击“新建”，粘贴一段完整 JD。', style='Empty.TLabel')

        form_card = card(body)
        body.add(form_card, weight=4)
        ttk.Label(form_card, text='岗位信息', style='CardTitle.TLabel').pack(anchor='w')
        grid = ttk.Frame(form_card, style='Card.TFrame')
        grid.pack(fill='x', pady=(8, 0))
        grid.columnconfigure(1, weight=1)
        self.company_var, _ = labeled_entry(grid, '公司名称 *', 0)
        self.title_var, _ = labeled_entry(grid, '岗位名称 *', 0, column=2)
        self.location_var, _ = labeled_entry(grid, '工作地点', 2)
        self.salary_var, _ = labeled_entry(grid, '薪资范围', 2, column=2)
        self.status_var, _ = labeled_combo(grid, '当前状态', JOB_STATUSES, 4)
        self.status_var.set('收藏')
        self.jd_text = labeled_text(form_card, '岗位描述 JD *', height=10)

        buttons = ttk.Frame(form_card, style='Card.TFrame')
        buttons.pack(fill='x', pady=(12, 0))
        ttk.Button(buttons, text='保存岗位', style='Primary.TButton', command=self.save_job).pack(side='left')
        ttk.Button(buttons, text='删除', style='Danger.TButton', command=self.delete_job).pack(side='left', padx=8)
        ttk.Button(buttons, text='清空表单', command=self.clear_form).pack(side='left')
        self.feedback = ttk.Label(form_card, text='', style='CardMuted.TLabel')
        self.feedback.pack(anchor='w', pady=(10, 0))

    def refresh(self):
        self.tree.delete(*self.tree.get_children())
        rows = self.app.db.conn.execute(
            '''SELECT id, company, title, status, location, updated_at
               FROM jobs ORDER BY updated_at DESC'''
        ).fetchall()
        for row in rows:
            self.tree.insert(
                '', 'end', iid=str(row['id']),
                values=(row['company'], row['title'], row['status'], row['location'], row['updated_at']),
            )
        if rows:
            self.empty_label.pack_forget()
        else:
            self.empty_label.pack(anchor='w', pady=18)
        if self.selected_id and self.tree.exists(str(self.selected_id)):
            self.tree.selection_set(str(self.selected_id))

    def clear_form(self):
        self.selected_id = None
        for var in (self.company_var, self.title_var, self.location_var, self.salary_var):
            var.set('')
        self.status_var.set('收藏')
        set_text(self.jd_text, '')
        self.feedback.config(text='')
        if self.tree.selection():
            self.tree.selection_remove(self.tree.selection())

    def on_select(self, _event=None):
        selection = self.tree.selection()
        if not selection:
            return
        job_id = int(selection[0])
        row = self.app.db.conn.execute('SELECT * FROM jobs WHERE id=?', (job_id,)).fetchone()
        if not row:
            return
        self.selected_id = job_id
        self.company_var.set(row['company'])
        self.title_var.set(row['title'])
        self.location_var.set(row['location'])
        self.salary_var.set(row['salary'])
        self.status_var.set(row['status'])
        set_text(self.jd_text, row['jd_text'])
        self.feedback.config(text='')

    def save_job(self):
        company = self.company_var.get().strip()
        title = self.title_var.get().strip()
        jd = get_text(self.jd_text)
        if not company or not title or not jd:
            messagebox.showwarning('信息不完整', '公司名称、岗位名称和 JD 内容为必填项。')
            return
        ts = now_text()
        values = (
            company, title, self.location_var.get().strip(), self.salary_var.get().strip(),
            self.status_var.get(), jd, ts,
        )
        if self.selected_id:
            self.app.db.conn.execute(
                '''UPDATE jobs SET company=?, title=?, location=?, salary=?, status=?, jd_text=?, updated_at=?
                   WHERE id=?''',
                values + (self.selected_id,),
            )
        else:
            cur = self.app.db.conn.execute(
                '''INSERT INTO jobs
                   (company, title, location, salary, status, jd_text, created_at, updated_at)
                   VALUES (?, ?, ?, ?, ?, ?, ?, ?)''',
                values + (ts,),
            )
            self.selected_id = cur.lastrowid
        self.app.db.conn.commit()
        self.feedback.config(text='已保存，数据在关闭应用后仍会保留。')
        self.refresh()

    def delete_job(self):
        if not self.selected_id:
            messagebox.showinfo('未选择岗位', '请先在左侧选择要删除的岗位。')
            return
        if not messagebox.askyesno('确认删除', '删除岗位会同时删除其匹配报告和投递记录，确定继续吗？'):
            return
        self.app.db.conn.execute('DELETE FROM jobs WHERE id=?', (self.selected_id,))
        self.app.db.conn.commit()
        self.clear_form()
        self.refresh()
