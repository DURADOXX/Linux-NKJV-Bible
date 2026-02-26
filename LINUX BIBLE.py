import sys
import os
import xml.etree.ElementTree as ET
from PyQt6.QtWidgets import (QApplication, QMainWindow, QVBoxLayout, QHBoxLayout, 
                             QPushButton, QTextBrowser, QWidget, QStackedWidget, 
                             QLabel, QScrollArea, QGridLayout, QFrame)
from PyQt6.QtCore import Qt

def resource_path(relative_path):
    """ Get absolute path to resource, works for dev and for PyInstaller """
    try:
        # PyInstaller creates a temp folder and stores path in _MEIPASS
        base_path = sys._MEIPASS
    except Exception:
        base_path = os.path.abspath(".")
    return os.path.join(base_path, relative_path)

class BibleApp(QMainWindow):
    def __init__(self):
        super().__init__()
        # 1. THEME VARIABLES
        self.fnt = "Inter, Roboto, Segoe UI, sans-serif"
        self.bg = "#1a1b26" 
        self.purp_light = "#d6bcfa" 
        self.purp_mid = "#bd93f9"   
        self.border_color = "#3b4252"
        self.purp_gradient = f"qlineargradient(x1:0, y1:0, x2:0, y2:1, stop:0 {self.purp_light}, stop:1.0 #9a67ea)"
        
        # GLOBAL SCROLLBAR STYLE
        self.scrollbar_style = f"""
            QScrollBar:vertical {{
                border: none;
                background: transparent;
                width: 10px;
                margin: 0px;
            }}
            QScrollBar::handle:vertical {{
                background: {self.purp_mid};
                min-height: 30px;
                border-radius: 5px;
            }}
            QScrollBar::handle:vertical:hover {{
                background: {self.purp_light};
            }}
            QScrollBar::add-line:vertical, QScrollBar::sub-line:vertical,
            QScrollBar::add-page:vertical, QScrollBar::sub-page:vertical {{
                background: none;
                height: 0px;
            }}
        """

        self.setWindowTitle("LINUX BIBLE")
        self.setGeometry(100, 100, 1000, 800)
        self.setMinimumSize(700, 500)

        self.db = {}
        self.cur_b, self.cur_c = "Genesis", 1
        self.load_data()
        self.book_list = list(self.db.keys())

        self.init_ui()

    def load_data(self):
        try:
            # Use the resource_path helper to find the XML file
            xml_path = resource_path('NKJV.xml')
            tree = ET.parse(xml_path)
            root = tree.getroot()
            for b in root.findall('b'):
                bn = b.get('n')
                self.db[bn] = {
                    int(c.get('n')): [
                        f'<table border="0" cellpadding="0" cellspacing="0" style="margin-bottom:12px; width:100%;">'
                        f'<tr><td width="40" valign="top" style="color:{self.purp_light}; font-weight:bold; font-size:15px; padding-top:4px;">{v.get("n")}</td>'
                        f'<td valign="top" style="color:white; font-size:19px; line-height:1.5;">{v.text if v.text else ""}</td></tr></table>' 
                        for v in c.findall('v')
                    ] for c in b.findall('c')
                }
        except Exception as e:
            print(f"Error loading XML: {e}")

    def init_ui(self):
        self.canvas = QWidget()
        self.setCentralWidget(self.canvas)
        self.canvas.setStyleSheet(f"background-color: {self.bg};")
        
        self.main_layout = QVBoxLayout(self.canvas)
        self.main_layout.setContentsMargins(15, 10, 15, 10)
        self.main_layout.setSpacing(0)

        # HEADER
        self.hdr = QFrame(); self.hdr.setFixedHeight(100)
        h_lay = QHBoxLayout(self.hdr)
        arrow_s = f"color: {self.purp_mid}; font-size: 50px; border: none; background: transparent;"
        
        prev = QPushButton("‹"); prev.setStyleSheet(arrow_s); prev.clicked.connect(self.prev_ch)
        self.nav_btn = QPushButton(f"{self.cur_b} {self.cur_c} ▾")
        self.nav_btn.setMinimumWidth(250)
        self.nav_btn.setStyleSheet(f"QPushButton {{ background: {self.purp_gradient}; color: {self.bg}; border-radius: 10px; font: bold 14px; padding: 10px 30px; border: none; }}")
        self.nav_btn.clicked.connect(self.toggle_sel)
        nxt = QPushButton("›"); nxt.setStyleSheet(arrow_s); nxt.clicked.connect(self.next_ch)
        
        h_lay.addWidget(prev); h_lay.addStretch(); h_lay.addWidget(self.nav_btn); h_lay.addStretch(); h_lay.addWidget(nxt)
        self.main_layout.addWidget(self.hdr)

        # CONTENT STACK
        self.stk = QStackedWidget()
        
        # Reader
        self.view = QTextBrowser()
        self.view.verticalScrollBar().setStyleSheet(self.scrollbar_style)
        self.view.setStyleSheet(f"border: none; background-color: transparent; color: white;")
        self.update_view()
        self.stk.addWidget(self.view)
        
        # Selector
        self.sel_stk = QStackedWidget()
        self.sel_stk.addWidget(self.create_book_grid())
        
        ch_page = QWidget(); ch_v = QVBoxLayout(ch_page)
        self.ch_grid = QGridLayout(); ch_w = QWidget(); ch_w.setLayout(self.ch_grid)
        scr = QScrollArea(); scr.setWidget(ch_w); scr.setWidgetResizable(True)
        scr.verticalScrollBar().setStyleSheet(self.scrollbar_style)
        scr.setStyleSheet("border: none; background: transparent;")
        
        back_btn = QPushButton("← RETURN TO BOOKS")
        back_btn.setStyleSheet(f"color: {self.purp_mid}; border: 1px solid {self.purp_mid}; padding: 10px; border-radius: 5px; background: transparent;")
        back_btn.clicked.connect(lambda: self.sel_stk.setCurrentIndex(0))
        
        ch_v.addWidget(back_btn); ch_v.addWidget(scr)
        self.sel_stk.addWidget(ch_page)
        self.stk.addWidget(self.sel_stk)
        
        self.main_layout.addWidget(self.stk)

        # FOOTER
        self.footer = QLabel("NEW KING JAMES VERSION")
        self.footer.setAlignment(Qt.AlignmentFlag.AlignCenter)
        self.footer.setStyleSheet(f"color: {self.purp_mid}; font-size: 11px; font-weight: bold; padding: 15px; border: none;")
        self.main_layout.addWidget(self.footer)

    def update_view(self):
        content = "".join(self.db.get(self.cur_b, {}).get(self.cur_c, ["..."]))
        html = f'<div style="font-family:{self.fnt}; padding:20px 5%;">{content}</div>'
        self.view.setHtml(html)

    def create_book_grid(self):
        scr = QScrollArea(); scr.setStyleSheet("border: none; background: transparent;")
        scr.verticalScrollBar().setStyleSheet(self.scrollbar_style)
        content = QWidget(); lay = QVBoxLayout(content)
        btn_s = f"background: {self.purp_gradient}; color: {self.bg}; border-radius: 6px; height: 40px; font: bold 11px; border: none;"
        
        for name, books in [("OLD TESTAMENT", self.book_list[:39]), ("NEW TESTAMENT", self.book_list[39:])]:
            lbl = QLabel(name); lbl.setStyleSheet(f"color: {self.purp_mid}; font-weight: bold; padding: 20px 0 10px 0; border: none;")
            lay.addWidget(lbl)
            grid = QGridLayout()
            for i, b in enumerate(books):
                btn = QPushButton(b); btn.setStyleSheet(btn_s)
                btn.clicked.connect(lambda _, n=b: self.show_chapters(n))
                grid.addWidget(btn, i // 4, i % 4)
            lay.addLayout(grid)
        
        scr.setWidget(content); scr.setWidgetResizable(True)
        return scr

    def show_chapters(self, b_name):
        self.cur_b = b_name
        while self.ch_grid.count():
            item = self.ch_grid.takeAt(0)
            if item.widget(): item.widget().deleteLater()
        
        btn_s = f"background: {self.purp_gradient}; color: {self.bg}; border-radius: 6px; height: 40px; font-weight: bold; border: none;"
        for i, c in enumerate(sorted(self.db[b_name].keys())):
            btn = QPushButton(str(c)); btn.setStyleSheet(btn_s)
            btn.clicked.connect(lambda _, v=c: self.finalize(v))
            self.ch_grid.addWidget(btn, i // 8, i % 8)
        self.sel_stk.setCurrentIndex(1)

    def toggle_sel(self):
        self.stk.setCurrentIndex(1 if self.stk.currentIndex() == 0 else 0)

    def finalize(self, c):
        self.cur_c = c; self.nav_btn.setText(f"{self.cur_b} {self.cur_c} ▾"); self.update_view(); self.stk.setCurrentIndex(0)

    def prev_ch(self):
        if self.cur_c > 1: self.finalize(self.cur_c - 1)
        elif self.book_list.index(self.cur_b) > 0:
            self.cur_b = self.book_list[self.book_list.index(self.cur_b)-1]
            self.finalize(max(self.db[self.cur_b].keys()))

    def next_ch(self):
        if self.cur_c < max(self.db[self.cur_b].keys()): self.finalize(self.cur_c + 1)
        elif self.book_list.index(self.cur_b) < len(self.book_list)-1:
            self.cur_b = self.book_list[self.book_list.index(self.cur_b)+1]
            self.finalize(1)

# Proper entry point
if __name__ == "__main__":
    app = QApplication(sys.argv)
    window = BibleApp()
    window.show()
    sys.exit(app.exec())