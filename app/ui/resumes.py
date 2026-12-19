from tkinter import messagebox, ttk

from ..database import now_text
from .widgets import get_text, labeled_entry, labeled_text, page_header, set_text, tree_with_scroll


class ResumesPage(ttk.Frame):
    def __init__(self, parent, app):
        super().__init__(parent)
        self.app = app
        self.selected_id = None
        page_header(self, '简历版本管理', '按数据分析、风控、运营等方向保存简历正文，便于针对不同 JD 做匹配。')
        body = ttk.PanedWindow(self, orient='horizontal')
        body.pack(fill='both', expand=True, padx=24, pady=(0, 20))

        list_card = ttk.Frame(body, style='Card.TFrame', padding=16)
        body.add(list_card, weight=3)
        top = ttk.Frame(list_card, style='Card.TFrame')
        top.pack(fill='x')
        ttk.Label(top, text='简历版本', style='CardTitle.TLabel').pack(side='left')
        ttk.Button(top, text='新建', command=self.clear_form).pack(side='right')
        self.tree = tree_with_scroll(
            list_card,
            ('name', 'direction', 'updated'),
            ('简历名称', '求职方向', '更新时间'),
            heights=16,
        )
        self.tree.bind('<<TreeviewSelect>>', self.on_select)
        self.empty_label = ttk.Label(list_card, text='还没有简历版本。点击“新建”，粘贴简历正文。', style='Empty.TLabel')

        form_card = ttk.Frame(body, style='Card.TFrame', padding=16)
        body.add(form_card, weight=4)
        ttk.Label(form_card, text='简历内容', style='CardTitle.TLabel').pack(anchor='w')
        grid = ttk.Frame(form_card, style='Card.TFrame')
        grid.pack(fill='x')
        grid.columnconfigure(1, weight=1)
        self.name_var, _ = labeled_entry(grid, '版本名称 *', 0)
        self.direction_var, _ = labeled_entry(grid, '目标方向 *', 0, column=2)
        self.content_text = labeled_text(form_card, '简历正文 *（可直接粘贴文本）', height=13)

        buttons = ttk.Frame(form_card, style='Card.TFrame')
        buttons.pack(fill='x', pady=(12, 0))
        ttk.Button(buttons, text='保存简历', style='Primary.TButton', command=self.save_resume).pack(side='left')
        ttk.Button(buttons, text='删除', style='Danger.TButton', command=self.delete_resume).pack(side='left', padx=8)
        ttk.Button(buttons, text='清空表单', command=self.clear_form).pack(side='left')
        self.feedback = ttk.Label(form_card, text='', style='CardMuted.TLabel')
        self.feedback.pack(anchor='w', pady=(10, 0))

    def refresh(self):
        self.tree.delete(*self.tree.get_children())
        rows = self.app.db.conn.execute(
            'SELECT id, name, target_direction, updated_at FROM resumes ORDER BY updated_at DESC'
        ).fetchall()
        for row in rows:
            self.tree.insert('', 'end', iid=str(row['id']),
                             values=(row['name'], row['target_direction'], row['updated_at']))
        if rows:
            self.empty_label.pack_forget()
        else:
            self.empty_label.pack(anchor='w', pady=18)
        if self.selected_id and self.tree.exists(str(self.selected_id)):
            self.tree.selection_set(str(self.selected_id))

    def clear_form(self):
        self.selected_id = None
        self.name_var.set('')
        self.direction_var.set('')
        set_text(self.content_text, '')
        self.feedback.config(text='')
        if self.tree.selection():
            self.tree.selection_remove(self.tree.selection())

    def on_select(self, _event=None):
        selection = self.tree.selection()
        if not selection:
            return
        row = self.app.db.conn.execute(
            'SELECT * FROM resumes WHERE id=?', (int(selection[0]),)
        ).fetchone()
        if not row:
            return
        self.selected_id = row['id']
        self.name_var.set(row['name'])
        self.direction_var.set(row['target_direction'])
        set_text(self.content_text, row['content'])

    def save_resume(self):
        name = self.name_var.get().strip()
        direction = self.direction_var.get().strip()
        content = get_text(self.content_text)
        if not name or not direction or not content:
            messagebox.showwarning('信息不完整', '版本名称、目标方向和简历正文均为必填项。')
            return
        ts = now_text()
        if self.selected_id:
            self.app.db.conn.execute(
                '''UPDATE resumes SET name=?, target_direction=?, content=?, updated_at=? WHERE id=?''',
                (name, direction, content, ts, self.selected_id),
            )
        else:
            cur = self.app.db.conn.execute(
                '''INSERT INTO resumes (name, target_direction, content, created_at, updated_at)
                   VALUES (?, ?, ?, ?, ?)''',
                (name, direction, content, ts, ts),
            )
            self.selected_id = cur.lastrowid
        self.app.db.conn.commit()
        self.feedback.config(text='简历已保存。')
        self.refresh()

    def delete_resume(self):
        if not self.selected_id:
            messagebox.showinfo('未选择简历', '请先选择要删除的简历版本。')
            return
        if not messagebox.askyesno('确认删除', '删除简历会同时删除对应匹配报告，确定继续吗？'):
            return
        self.app.db.conn.execute('DELETE FROM resumes WHERE id=?', (self.selected_id,))
        self.app.db.conn.commit()
        self.clear_form()
        self.refresh()
