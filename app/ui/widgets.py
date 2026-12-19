import tkinter as tk
from tkinter import ttk

from .theme import COLORS, FONTS


def page_header(parent, title, subtitle):
    frame = ttk.Frame(parent)
    frame.pack(fill='x', padx=24, pady=(20, 14))
    ttk.Label(frame, text=title, style='Title.TLabel').pack(anchor='w')
    if subtitle:
        ttk.Label(frame, text=subtitle, style='Subtitle.TLabel').pack(anchor='w', pady=(4, 0))
    return frame


def card(parent, padding=16):
    frame = ttk.Frame(parent, style='Card.TFrame', padding=padding)
    return frame


def labeled_entry(parent, label, row, column=0, width=34, sticky='ew'):
    ttk.Label(parent, text=label).grid(row=row, column=column, sticky='w', pady=(8, 4), padx=(0, 10))
    var = tk.StringVar()
    entry = ttk.Entry(parent, textvariable=var, width=width)
    entry.grid(row=row + 1, column=column, sticky=sticky, pady=(0, 4), padx=(0, 10))
    return var, entry


def labeled_combo(parent, label, values, row, column=0, width=32):
    ttk.Label(parent, text=label).grid(row=row, column=column, sticky='w', pady=(8, 4), padx=(0, 10))
    var = tk.StringVar()
    combo = ttk.Combobox(parent, textvariable=var, values=values, width=width, state='readonly')
    combo.grid(row=row + 1, column=column, sticky='ew', pady=(0, 4), padx=(0, 10))
    return var, combo


def labeled_text(parent, label, height=8):
    ttk.Label(parent, text=label).pack(anchor='w', pady=(10, 4))
    frame = ttk.Frame(parent)
    frame.pack(fill='both', expand=True)
    text = tk.Text(frame, height=height, wrap='word', relief='solid', borderwidth=1,
                   background='#ffffff', foreground=COLORS['text'], font=FONTS['body'],
                   padx=10, pady=8, insertbackground=COLORS['text'])
    scrollbar = ttk.Scrollbar(frame, orient='vertical', command=text.yview)
    text.configure(yscrollcommand=scrollbar.set)
    text.pack(side='left', fill='both', expand=True)
    scrollbar.pack(side='right', fill='y')
    return text


def set_text(widget, value):
    widget.delete('1.0', 'end')
    widget.insert('1.0', value or '')


def get_text(widget):
    return widget.get('1.0', 'end').strip()


def clear_frame(frame):
    for child in frame.winfo_children():
        child.destroy()


def show_empty(container, message):
    clear_frame(container)
    box = card(container, padding=28)
    box.pack(fill='both', expand=True, padx=24, pady=24)
    ttk.Label(box, text='暂无内容', style='CardTitle.TLabel').pack(anchor='w')
    ttk.Label(box, text=message, style='CardMuted.TLabel', wraplength=620).pack(anchor='w', pady=(8, 0))


def tree_with_scroll(parent, columns, headings, heights=12):
    frame = ttk.Frame(parent)
    frame.pack(fill='both', expand=True)
    tree = ttk.Treeview(frame, columns=columns, show='headings', height=heights)
    for col, heading in zip(columns, headings):
        tree.heading(col, text=heading)
        tree.column(col, anchor='w', width=140)
    scrollbar = ttk.Scrollbar(frame, orient='vertical', command=tree.yview)
    tree.configure(yscrollcommand=scrollbar.set)
    tree.pack(side='left', fill='both', expand=True)
    scrollbar.pack(side='right', fill='y')
    return tree
