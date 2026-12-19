from datetime import datetime
import tkinter as tk
from tkinter import messagebox, ttk

from ..database import now_text, today_text
from .widgets import labeled_combo, labeled_entry, page_header, tree_with_scroll

APP_STATUSES = ['待投递', '已投递', '笔试', '面试', 'Offer', '已拒绝', '已结束']


class ApplicationsPage(ttk.Frame):
    def __init__(self, parent, app):
        super().__init__(parent)
        self.app = app
        self.selected_id = None
        self.job_options = {}
        page_header(self, '投递记录与跟进', '记录投递渠道、当前状态、下一步动作和跟进日期，形成求职闭环。')

        body = ttk.PanedWindow(self, orient='horizontal')
        body.pack(fill='both', expand=True, padx=24, pady=(0, 20))

        list_card = ttk.Frame(body, style='Card.TFrame', padding=16)
        body.add(list_card, weight=4)
        ttk.Label(list_card, text='投递列表', style='CardTitle.TLabel').pack(anchor='w')
        self.tree = tree_with_scroll(
            list_card,
            ('job', 'applied_date', 'status', 'next_date', 'next_action'),
            ('岗位', '投递日期', '状态', '下次日期', '下一步动作'),
            heights=16,
        )
        self.tree.bind('<<TreeviewSelect>>', self.on_select)
        self.empty_label = ttk.Label(list_card, text='还没有投递记录。选择右侧岗位并保存第一条记录。', style='Empty.TLabel')

        form_card = ttk.Frame(body, style='Card.TFrame', padding=16)
        body.add(form_card, weight=3)
        ttk.Label(form_card, text='投递详情', style='CardTitle.TLabel').pack(anchor='w')
        grid = ttk.Frame(form_card, style='Card.TFrame')
        grid.pack(fill='x')
        grid.columnconfigure(1, weight=1)

        self.job_var, self.job_combo = labeled_combo(grid, '对应岗位 *', [], 0)
        self.date_var, _ = labeled_entry(grid, '投递日期', 2)
        self.date_var.set(today_text())
        self.status_var, _ = labeled_combo(grid, '当前状态', APP_STATUSES, 4)
        self.status_var.set('已投递')
        self.channel_var, _ = labeled_entry(grid, '投递渠道', 6)
        self.next_date_var, _ = labeled_entry(grid, '下次跟进日期（YYYY-MM-DD）', 8)
        self.action_var, _ = labeled_entry(grid, '下一步动作', 10)

        ttk.Label(form_card, text='备注').pack(anchor='w', pady=(10, 4))
        self.notes_text = tk.Text(form_card, height=6, wrap='word', relief='solid', borderwidth=1)
        self.notes_text.pack(fill='x')

        buttons = ttk.Frame(form_card, style='Card.TFrame')
        buttons.pack(fill='x', pady=12)
        ttk.Button(buttons, text='保存记录', style='Primary.TButton', command=self.save).pack(side='left')
        ttk.Button(buttons, text='删除', style='Danger.TButton', command=self.delete).pack(side='left', padx=8)
        ttk.Button(buttons, text='清空', command=self.clear_form).pack(side='left')
        self.feedback = ttk.Label(form_card, text='', style='CardMuted.TLabel')
        self.feedback.pack(anchor='w')

    def refresh_jobs(self):
        rows = self.app.db.conn.execute('SELECT id, company, title FROM jobs ORDER BY updated_at DESC').fetchall()
        self.job_options = {f'{row["company"]} · {row["title"]}': row['id'] for row in rows}
        self.job_combo['values'] = list(self.job_options.keys())
        if rows and not self.job_var.get():
            self.job_var.set(next(iter(self.job_options)))

    def refresh(self):
        self.refresh_jobs()
        self.tree.delete(*self.tree.get_children())
        rows = self.app.db.conn.execute(
            '''SELECT a.*, j.company, j.title FROM applications a
               JOIN jobs j ON j.id = a.job_id
               ORDER BY CASE WHEN a.next_date = '' THEN 1 ELSE 0 END, a.next_date DESC, a.updated_at DESC'''
        ).fetchall()
        for row in rows:
            self.tree.insert(
                '', 'end', iid=str(row['id']),
                values=(
                    f'{row["company"]} · {row["title"]}', row['applied_date'], row['status'],
                    row['next_date'], row['next_action'],
                ),
            )
        if rows:
            self.empty_label.pack_forget()
        else:
            self.empty_label.pack(anchor='w', pady=18)
        if self.selected_id and self.tree.exists(str(self.selected_id)):
            self.tree.selection_set(str(self.selected_id))

    def clear_form(self):
        self.selected_id = None
        self.date_var.set(today_text())
        self.status_var.set('已投递')
        for var in (self.channel_var, self.next_date_var, self.action_var):
            var.set('')
        self.notes_text.delete('1.0', 'end')
        self.feedback.config(text='')
        if self.tree.selection():
            self.tree.selection_remove(self.tree.selection())

    def on_select(self, _event=None):
        selection = self.tree.selection()
        if not selection:
            return
        row = self.app.db.conn.execute(
            'SELECT * FROM applications WHERE id=?', (int(selection[0]),)
        ).fetchone()
        if not row:
            return
        self.selected_id = row['id']
        job = self.app.db.conn.execute('SELECT company, title FROM jobs WHERE id=?', (row['job_id'],)).fetchone()
        if job:
            label = f'{job["company"]} · {job["title"]}'
            if label not in self.job_options:
                self.refresh_jobs()
            self.job_var.set(label)
        self.date_var.set(row['applied_date'])
        self.status_var.set(row['status'])
        self.channel_var.set(row['channel'])
        self.next_date_var.set(row['next_date'])
        self.action_var.set(row['next_action'])
        self.notes_text.delete('1.0', 'end')
        self.notes_text.insert('1.0', row['notes'])

    def validate_date(self, value, label):
        if not value:
            return True
        try:
            datetime.strptime(value, '%Y-%m-%d')
            return True
        except ValueError:
            messagebox.showwarning('日期格式错误', f'{label}需要使用 YYYY-MM-DD 格式。')
            return False

    def save(self):
        job_id = self.job_options.get(self.job_var.get())
        if not job_id:
            messagebox.showwarning('缺少岗位', '请先在“岗位管理”中创建岗位，再添加投递记录。')
            return
        applied_date = self.date_var.get().strip() or today_text()
        next_date = self.next_date_var.get().strip()
        if not self.validate_date(applied_date, '投递日期') or not self.validate_date(next_date, '跟进日期'):
            return
        notes = self.notes_text.get('1.0', 'end').strip()
        ts = now_text()
        values = (
            job_id, applied_date, self.status_var.get(), self.channel_var.get().strip(),
            self.action_var.get().strip(), next_date, notes, ts,
        )
        if self.selected_id:
            self.app.db.conn.execute(
                '''UPDATE applications SET job_id=?, applied_date=?, status=?, channel=?,
                   next_action=?, next_date=?, notes=?, updated_at=? WHERE id=?''',
                values + (self.selected_id,),
            )
        else:
            cur = self.app.db.conn.execute(
                '''INSERT INTO applications
                   (job_id, applied_date, status, channel, next_action, next_date, notes, created_at, updated_at)
                   VALUES (?, ?, ?, ?, ?, ?, ?, ?, ?)''',
                values + (ts,),
            )
            self.selected_id = cur.lastrowid
        self.app.db.conn.commit()
        self.feedback.config(text='投递记录已保存。')
        self.refresh()

    def delete(self):
        if not self.selected_id:
            messagebox.showinfo('未选择记录', '请先选择要删除的投递记录。')
            return
        if not messagebox.askyesno('确认删除', '确定删除这条投递记录吗？'):
            return
        self.app.db.conn.execute('DELETE FROM applications WHERE id=?', (self.selected_id,))
        self.app.db.conn.commit()
        self.clear_form()
        self.refresh()
