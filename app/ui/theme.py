import tkinter as tk
from tkinter import ttk

COLORS = {
    'bg': '#f4f6fb',
    'card': '#ffffff',
    'sidebar': '#14213d',
    'sidebar_active': '#2f6fed',
    'text': '#1f2937',
    'muted': '#6b7280',
    'border': '#dbe2ef',
    'primary': '#2f6fed',
    'primary_dark': '#1f56c8',
    'danger': '#dc2626',
    'success': '#16a34a',
    'warning': '#d97706',
}

FONT_FAMILY = 'Microsoft YaHei UI'
FONTS = {
    'title': (FONT_FAMILY, 20, 'bold'),
    'subtitle': (FONT_FAMILY, 11),
    'section': (FONT_FAMILY, 13, 'bold'),
    'body': (FONT_FAMILY, 10),
    'small': (FONT_FAMILY, 9),
    'button': (FONT_FAMILY, 10, 'bold'),
    'metric': (FONT_FAMILY, 26, 'bold'),
}


def setup_style(root):
    root.configure(bg=COLORS['bg'])
    style = ttk.Style(root)
    try:
        style.theme_use('clam')
    except tk.TclError:
        pass

    style.configure('.', background=COLORS['bg'], foreground=COLORS['text'], font=FONTS['body'])
    style.configure('TFrame', background=COLORS['bg'])
    style.configure('Card.TFrame', background=COLORS['card'], relief='solid', bordercolor=COLORS['border'], borderwidth=1)
    style.configure('Sidebar.TFrame', background=COLORS['sidebar'])
    style.configure('Sidebar.TLabel', background=COLORS['sidebar'], foreground='#ffffff', font=FONTS['section'])
    style.configure('SidebarMuted.TLabel', background=COLORS['sidebar'], foreground='#b8c2d6', font=FONTS['small'])
    style.configure('Title.TLabel', background=COLORS['bg'], foreground=COLORS['text'], font=FONTS['title'])
    style.configure('Subtitle.TLabel', background=COLORS['bg'], foreground=COLORS['muted'], font=FONTS['subtitle'])
    style.configure('CardTitle.TLabel', background=COLORS['card'], foreground=COLORS['text'], font=FONTS['section'])
    style.configure('CardMuted.TLabel', background=COLORS['card'], foreground=COLORS['muted'], font=FONTS['small'])
    style.configure('Metric.TLabel', background=COLORS['card'], foreground=COLORS['primary'], font=FONTS['metric'])
    style.configure('Empty.TLabel', background=COLORS['card'], foreground=COLORS['muted'], font=FONTS['body'])

    style.configure('TLabel', background=COLORS['bg'], foreground=COLORS['text'], font=FONTS['body'])
    style.configure('TButton', padding=(12, 7), borderwidth=0, focusthickness=0, font=FONTS['button'])
    style.map('TButton', background=[('active', '#e8eefc'), ('disabled', '#e5e7eb')])
    style.configure('Primary.TButton', background=COLORS['primary'], foreground='#ffffff')
    style.map('Primary.TButton',
              background=[('active', COLORS['primary_dark']), ('disabled', '#9db8f2')],
              foreground=[('disabled', '#ffffff')])
    style.configure('Danger.TButton', foreground=COLORS['danger'])
    style.configure('Nav.TButton', background=COLORS['sidebar'], foreground='#dce4f5', padding=(18, 12), anchor='w')
    style.map('Nav.TButton',
              background=[('active', '#24365c'), ('selected', COLORS['sidebar_active'])],
              foreground=[('active', '#ffffff'), ('selected', '#ffffff')])

    style.configure('TEntry', fieldbackground='#ffffff', bordercolor=COLORS['border'], padding=7)
    style.configure('TCombobox', fieldbackground='#ffffff', padding=6)
    style.configure('TNotebook', background=COLORS['bg'], borderwidth=0)
    style.configure('TNotebook.Tab', padding=(16, 8), font=FONTS['body'])
    style.map('TNotebook.Tab', background=[('selected', '#ffffff')])

    style.configure('Treeview',
                    background='#ffffff',
                    fieldbackground='#ffffff',
                    foreground=COLORS['text'],
                    rowheight=30,
                    bordercolor=COLORS['border'],
                    font=FONTS['body'])
    style.configure('Treeview.Heading', font=(FONT_FAMILY, 10, 'bold'), background='#eef2f9', foreground=COLORS['text'])
    style.map('Treeview', background=[('selected', '#dbe7ff')], foreground=[('selected', COLORS['text'])])

    root.option_add('*TearOff', False)
    root.option_add('*Font', FONTS['body'])
