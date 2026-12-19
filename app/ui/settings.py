import threading
import tkinter as tk
from tkinter import messagebox, ttk

from ..ai import AIError, test_connection
from ..config import CONFIG_PATH, DB_PATH, save_config
from .theme import COLORS
from .widgets import page_header


class SettingsPage(ttk.Frame):
    def __init__(self, parent, app):
        super().__init__(parent)
        self.app = app
        page_header(self, 'AI 服务与数据设置', '应用使用兼容 OpenAI Chat Completions 协议的模型服务。API Key 只保存在本机配置文件中。')

        card = ttk.Frame(self, style='Card.TFrame', padding=20)
        card.pack(fill='x', padx=24, pady=(0, 16))
        card.columnconfigure(1, weight=1)

        ttk.Label(card, text='接口地址 Base URL').grid(row=0, column=0, sticky='w', pady=8, padx=(0, 12))
        self.base_var = tk.StringVar(value=app.config.get('base_url', ''))
        ttk.Entry(card, textvariable=self.base_var).grid(row=0, column=1, sticky='ew', pady=8)

        ttk.Label(card, text='API Key').grid(row=1, column=0, sticky='w', pady=8, padx=(0, 12))
        self.key_var = tk.StringVar(value=app.config.get('api_key', ''))
        ttk.Entry(card, textvariable=self.key_var, show='*').grid(row=1, column=1, sticky='ew', pady=8)

        ttk.Label(card, text='模型名称').grid(row=2, column=0, sticky='w', pady=8, padx=(0, 12))
        self.model_var = tk.StringVar(value=app.config.get('model', ''))
        ttk.Entry(card, textvariable=self.model_var).grid(row=2, column=1, sticky='ew', pady=8)

        ttk.Label(card, text='超时秒数').grid(row=3, column=0, sticky='w', pady=8, padx=(0, 12))
        self.timeout_var = tk.StringVar(value=str(app.config.get('timeout', 45)))
        ttk.Entry(card, textvariable=self.timeout_var, width=12).grid(row=3, column=1, sticky='w', pady=8)

        buttons = ttk.Frame(card, style='Card.TFrame')
        buttons.grid(row=4, column=0, columnspan=2, sticky='w', pady=(14, 4))
        ttk.Button(buttons, text='保存设置', style='Primary.TButton', command=self.save).pack(side='left')
        self.test_button = ttk.Button(buttons, text='测试连接', command=self.test)
        self.test_button.pack(side='left', padx=10)
        self.status = ttk.Label(card, text='', style='CardMuted.TLabel')
        self.status.grid(row=5, column=0, columnspan=2, sticky='w', pady=(10, 0))

        info = ttk.Frame(self, style='Card.TFrame', padding=20)
        info.pack(fill='x', padx=24)
        ttk.Label(info, text='本机数据位置', style='CardTitle.TLabel').pack(anchor='w')
        ttk.Label(info, text=f'数据库：{DB_PATH}', wraplength=900).pack(anchor='w', pady=(10, 4))
        ttk.Label(info, text=f'配置文件：{CONFIG_PATH}', wraplength=900).pack(anchor='w')
        ttk.Label(
            info,
            text='常见配置：硅基流动可使用 https://api.siliconflow.cn/v1 和 THUDM/GLM-4-9B-0414；'
                 'DeepSeek 使用 https://api.deepseek.com/v1 和 deepseek-chat；'
                 '本地 Ollama 可使用 http://localhost:11434/v1，API Key 留空，模型名按本地已拉取模型填写。',
            foreground=COLORS['muted'],
            wraplength=900,
        ).pack(anchor='w', pady=(12, 0))

    def save(self):
        try:
            timeout = int(self.timeout_var.get().strip())
            if timeout < 5 or timeout > 300:
                raise ValueError
        except ValueError:
            messagebox.showwarning('超时时间无效', '超时秒数需要是 5 到 300 之间的整数。')
            return
        self.app.config.update({
            'base_url': self.base_var.get().strip().rstrip('/'),
            'api_key': self.key_var.get().strip(),
            'model': self.model_var.get().strip(),
            'timeout': timeout,
        })
        save_config(self.app.config)
        self.status.config(text='设置已保存。', foreground=COLORS['success'])

    def test(self):
        self.save()
        self.test_button.configure(state='disabled')
        self.status.config(text='正在测试模型连接……', foreground=COLORS['primary'])
        config = self.app.config.copy()

        def worker():
            try:
                result = test_connection(config)
                self.after(0, lambda: self.test_success(result))
            except AIError as exc:
                self.after(0, lambda: self.test_error(str(exc)))
            except Exception as exc:
                self.after(0, lambda: self.test_error(f'未知错误：{exc}'))

        threading.Thread(target=worker, daemon=True).start()

    def test_success(self, result):
        self.test_button.configure(state='normal')
        self.status.config(text=f'连接成功，模型返回：{result}', foreground=COLORS['success'])

    def test_error(self, message):
        self.test_button.configure(state='normal')
        self.status.config(text=message, foreground=COLORS['danger'])
        messagebox.showerror('连接失败', message)
