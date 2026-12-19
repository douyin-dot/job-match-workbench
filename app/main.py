import tkinter as tk
from tkinter import ttk

from .config import APP_NAME, load_config
from .database import Database
from .ui.applications import ApplicationsPage
from .ui.dashboard import DashboardPage
from .ui.jobs import JobsPage
from .ui.matching import MatchingPage
from .ui.resumes import ResumesPage
from .ui.settings import SettingsPage
from .ui.theme import COLORS, FONTS, setup_style


class JobMatchApp(tk.Tk):
    def __init__(self):
        super().__init__()
        self.title('数智求职匹配工作台')
        self.geometry('1240x820')
        self.minsize(1080, 700)
        self.configure(bg=COLORS['bg'])
        setup_style(self)

        self.config_data = load_config()
        self.db = Database()

        self.grid_columnconfigure(1, weight=1)
        self.grid_rowconfigure(0, weight=1)

        self.sidebar = ttk.Frame(self, style='Sidebar.TFrame', padding=(0, 22, 0, 18))
        self.sidebar.grid(row=0, column=0, sticky='nsw')
        self.sidebar.configure(width=224)
        self.sidebar.grid_propagate(False)

        ttk.Label(self.sidebar, text='求职匹配工作台', style='Sidebar.TLabel',
                  font=(FONTS['title'][0], 15, 'bold')).pack(anchor='w', padx=22)
        ttk.Label(self.sidebar, text='Job Match Workbench', style='SidebarMuted.TLabel').pack(anchor='w', padx=22, pady=(4, 24))

        self.content = ttk.Frame(self)
        self.content.grid(row=0, column=1, sticky='nsew')
        self.content.grid_rowconfigure(0, weight=1)
        self.content.grid_columnconfigure(0, weight=1)

        self.pages = {}
        self.nav_buttons = {}
        nav_items = [
            ('dashboard', '总览', DashboardPage),
            ('jobs', '岗位管理', JobsPage),
            ('resumes', '简历管理', ResumesPage),
            ('matching', 'AI 匹配', MatchingPage),
            ('applications', '投递记录', ApplicationsPage),
            ('settings', '设置', SettingsPage),
        ]
        for key, label, page_class in nav_items:
            button = ttk.Button(
                self.sidebar, text=label, style='Nav.TButton',
                command=lambda k=key: self.show_page(k),
            )
            button.pack(fill='x', padx=12, pady=3)
            self.nav_buttons[key] = button
            page = page_class(self.content, self)
            page.grid(row=0, column=0, sticky='nsew')
            self.pages[key] = page

        ttk.Label(
            self.sidebar,
            text='本地数据库 · AI 报告可保存\n异常时保留输入并提示重试',
            style='SidebarMuted.TLabel',
            justify='left',
        ).pack(side='bottom', anchor='w', padx=22)

        self.protocol('WM_DELETE_WINDOW', self.on_close)
        self.show_page('dashboard')

    @property
    def config(self):
        return self.config_data

    def show_page(self, key):
        for name, button in self.nav_buttons.items():
            if name == key:
                button.state(['selected'])
            else:
                button.state(['!selected'])
        page = self.pages[key]
        if hasattr(page, 'refresh'):
            page.refresh()
        page.tkraise()

    def on_close(self):
        try:
            self.db.close()
        finally:
            self.destroy()


def main():
    app = JobMatchApp()
    app.mainloop()


if __name__ == '__main__':
    main()
