import os
import tkinter as tk
from tkinter import filedialog, messagebox, font as tkfont
import ebooklib
from ebooklib import epub
from bs4 import BeautifulSoup

def load_epub(file_path):
    book = epub.read_epub(file_path)
    chapters = []
    for item in book.get_items():
        if item.get_type() == ebooklib.ITEM_DOCUMENT:
            soup = BeautifulSoup(item.get_content(), 'html.parser')
            for script in soup(['script', 'style']):
                script.decompose()
            text_blocks = []
            for element in soup.find_all(['p', 'h1', 'h2', 'h3', 'h4', 'h5', 'h6']):
                text = element.get_text().strip()
                if text and len(text) > 10:
                    text_blocks.append((element.name, text))
            if text_blocks:
                chapters.append((item.get_name() or item.get_id(), text_blocks))
    return chapters

def create_preview_gui(chapters):
    root = tk.Tk()
    root.title("EPUB Formatting Preview")
    root.geometry("900x700")
    instruction_frame = tk.Frame(root, bg="#ffffcc", padx=10, pady=5)
    instruction_frame.pack(fill="x")
    instruction_text = "Look for: Headers in normal text, paragraphs split oddly, missing line breaks, or wrong font sizes"
    tk.Label(instruction_frame, text=instruction_text, bg="#ffffcc", font=("Arial", 10)).pack()
    frame = tk.Frame(root)
    frame.pack(fill=tk.BOTH, expand=True)
    canvas = tk.Canvas(frame, bg="white")
    scrollbar = tk.Scrollbar(frame, orient="vertical", command=canvas.yview)
    scrollable_frame = tk.Frame(canvas, bg="white")
    scrollable_frame.bind("<Configure>", lambda e: canvas.configure(scrollregion=canvas.bbox("all")))
    canvas.create_window((0, 0), window=scrollable_frame, anchor="nw")
    canvas.configure(yscrollcommand=scrollbar.set)
    canvas.pack(side="left", fill="both", expand=True)
    scrollbar.pack(side="right", fill="y")
    default_font = tkfont.Font(family="Georgia", size=11)
    h1_font = tkfont.Font(family="Georgia", size=18, weight="bold")
    h2_font = tkfont.Font(family="Georgia", size=16, weight="bold")
    h3_font = tkfont.Font(family="Georgia", size=14, weight="bold")
    max_chapters = 3
    max_blocks_per_chapter = 15
    for chapter_idx, (chapter_name, blocks) in enumerate(chapters[:max_chapters]):
        chapter_header = tk.Frame(scrollable_frame, bg="#2c3e50", padx=10, pady=8)
        chapter_header.pack(fill="x", pady=(15, 0))
        tk.Label(chapter_header, text=f"Chapter {chapter_idx + 1}: {chapter_name[:60]}", font=("Arial", 11, "bold"), fg="white", bg="#2c3e50").pack(anchor="w")
        content_frame = tk.Frame(scrollable_frame, bg="white", padx=20, pady=10)
        content_frame.pack(fill="x")
        for block_idx, (tag, text) in enumerate(blocks[:max_blocks_per_chapter]):
            if tag in ['h1', 'h2', 'h3']:
                if tag == 'h1':
                    block_font = h1_font
                elif tag == 'h2':
                    block_font = h2_font
                else:
                    block_font = h3_font
                block_label = tk.Label(content_frame, text=text, wraplength=800, justify="left", font=block_font, bg="white", anchor="w")
                block_label.pack(fill="x", pady=(15, 5))
            else:
                block_label = tk.Label(content_frame, text=text, wraplength=800, justify="left", font=default_font, bg="white", anchor="w")
                block_label.pack(fill="x", pady=3)
        if len(blocks) > max_blocks_per_chapter:
            tk.Label(content_frame, text=f"[...{len(blocks) - max_blocks_per_chapter} more blocks...]", font=("Arial", 9, "italic"), fg="#7f8c8d", bg="white").pack(pady=5)
    if len(chapters) > max_chapters:
        tk.Label(scrollable_frame, text=f"[...{len(chapters) - max_chapters} more chapters not shown...]", font=("Arial", 10, "italic"), fg="#7f8c8d", bg="white").pack(pady=20)
    close_button = tk.Button(root, text="Close", command=root.quit, font=("Arial", 11), padx=20, pady=5)
    close_button.pack(pady=15)
    root.mainloop()

epub_path = filedialog.askopenfilename(title="Select EPUB File", filetypes=[("EPUB files", "*.epub")])
if not epub_path:
    exit()
chapters = load_epub(epub_path)
if not chapters:
    messagebox.showerror("Error", "No readable content found in EPUB")
    exit()
create_preview_gui(chapters)
