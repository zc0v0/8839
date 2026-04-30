import tkinter as tk
from tkinter import ttk, messagebox
import threading
import queue
import time
import copy

from ui_styles import COLORS, FONTS, RARITY_COLORS, RARITY_NAMES, DIFFICULTY_DISPLAY
from player import Player
from gacha import GachaSystem
from battle import BattleSystem
from config import (
    SINGLE_PULL_COST, TEN_PULL_COST, MAX_TEAM_SIZE, CHARACTERS
)


class RoundedWidget:
    @staticmethod
    def create_rounded_rect(canvas, x1, y1, x2, y2, radius=20, **kwargs):
        points = [
            x1+radius, y1,
            x2-radius, y1,
            x2, y1,
            x2, y1+radius,
            x2, y2-radius,
            x2, y2,
            x2-radius, y2,
            x1+radius, y2,
            x1, y2,
            x1, y2-radius,
            x1, y1+radius,
            x1, y1,
        ]
        return canvas.create_polygon(points, **kwargs, smooth=True)


class CharacterCard:
    def __init__(self, parent, character, x, y, size=120, callback=None, is_enemy=False):
        self.parent = parent
        self.character = character
        self.x = x
        self.y = y
        self.size = size
        self.callback = callback
        self.is_enemy = is_enemy
        
        self.rarity_color = RARITY_COLORS.get(character.rarity, COLORS['text_dark'])
        if is_enemy:
            self.rarity_color = COLORS['enemy_red']
        
        self._draw()
    
    def _draw(self):
        bg_color = COLORS['bg_medium']
        
        self.bg = RoundedWidget.create_rounded_rect(
            self.parent,
            self.x, self.y,
            self.x + self.size, self.y + self.size + 50,
            radius=12,
            fill=bg_color, outline=self.rarity_color, width=2
        )
        
        self.name_bg = RoundedWidget.create_rounded_rect(
            self.parent,
            self.x + 8, self.y + self.size - 5,
            self.x + self.size - 8, self.y + self.size + 22,
            radius=6,
            fill=self.rarity_color, outline=''
        )
        
        self.name_text = self.parent.create_text(
            self.x + self.size / 2, self.y + self.size + 8,
            text=self.character.name,
            fill='white', font=FONTS['normal']
        )
        
        rarity_text = RARITY_NAMES.get(self.character.rarity, self.character.rarity)
        if self.is_enemy:
            rarity_text = f"Lv.{getattr(self.character, 'level', 1)}"
        
        self.rarity_text = self.parent.create_text(
            self.x + self.size / 2, self.y + self.size + 38,
            text=rarity_text,
            fill=self.rarity_color, font=FONTS['small']
        )
        
        if hasattr(self.character, 'current_hp') and hasattr(self.character, 'max_hp'):
            hp_percent = self.character.current_hp / self.character.max_hp if self.character.max_hp > 0 else 0
            hp_color = COLORS['hp_green'] if hp_percent > 0.5 else (COLORS['hp_yellow'] if hp_percent > 0.25 else COLORS['hp_red'])
            
            self.hp_bg = self.parent.create_rectangle(
                self.x + 10, self.y + self.size + 45,
                self.x + self.size - 10, self.y + self.size + 55,
                fill=COLORS['bg_dark'], outline=''
            )
            
            hp_width = max(0, (self.size - 20) * hp_percent)
            self.hp_fill = self.parent.create_rectangle(
                self.x + 10, self.y + self.size + 45,
                self.x + 10 + hp_width, self.y + self.size + 55,
                fill=hp_color, outline=''
            )


class GachaCard:
    def __init__(self, parent, x, y, size=130):
        self.parent = parent
        self.x = x
        self.y = y
        self.size = size
        self.character = None
        self.revealed = False
        self.bg_id = None
        self.question_id = None
        self.hint_id = None
        self._draw_back()
    
    def _draw_back(self):
        self.bg_id = RoundedWidget.create_rounded_rect(
            self.parent,
            self.x, self.y,
            self.x + self.size, self.y + self.size + 45,
            radius=12,
            fill=COLORS['accent'], outline=COLORS['gold'], width=3
        )
        
        self.question_id = self.parent.create_text(
            self.x + self.size / 2, self.y + self.size / 2,
            text="?",
            fill='white', font=('Microsoft YaHei UI', 42, 'bold')
        )
        
        self.hint_id = self.parent.create_text(
            self.x + self.size / 2, self.y + self.size + 22,
            text="点击揭晓",
            fill='white', font=FONTS['small']
        )
    
    def reveal(self, character):
        self.character = character
        self.revealed = True
        
        if self.bg_id:
            self.parent.delete(self.bg_id)
        if self.question_id:
            self.parent.delete(self.question_id)
        if self.hint_id:
            self.parent.delete(self.hint_id)
        
        rarity_color = RARITY_COLORS.get(character.rarity, COLORS['text_dark'])
        
        self.bg_id = RoundedWidget.create_rounded_rect(
            self.parent,
            self.x, self.y,
            self.x + self.size, self.y + self.size + 45,
            radius=12,
            fill=COLORS['bg_medium'], outline=rarity_color, width=3
        )
        
        self.name_bg = RoundedWidget.create_rounded_rect(
            self.parent,
            self.x + 8, self.y + self.size - 8,
            self.x + self.size - 8, self.y + self.size + 20,
            radius=6,
            fill=rarity_color, outline=''
        )
        
        self.name_text = self.parent.create_text(
            self.x + self.size / 2, self.y + self.size + 6,
            text=character.name,
            fill='white', font=FONTS['normal_bold']
        )
        
        self.rarity_text = self.parent.create_text(
            self.x + self.size / 2, self.y + 12,
            text=f"[{RARITY_NAMES.get(character.rarity, character.rarity)}]",
            fill=rarity_color, font=FONTS['small']
        )
        
        stats = f"HP:{character.max_hp}\nATK:{character.atk}\nDEF:{character.defense}\nSPD:{character.speed}"
        self.stats_text = self.parent.create_text(
            self.x + self.size / 2, self.y + self.size / 2,
            text=stats,
            fill=COLORS['text'], font=FONTS['small'], justify='center'
        )


class MainApp:
    def __init__(self, root):
        self.root = root
        self.root.title("抽卡对战游戏")
        self.root.geometry("1100x750")
        self.root.minsize(1000, 650)
        self.root.configure(bg=COLORS['bg_dark'])
        
        self.player = Player.load()
        self.gacha = GachaSystem()
        self.message_queue = queue.Queue()
        
        self.current_page = None
        self.pages = {}
        self.gacha_results_container = None
        
        self._setup_styles()
        self._create_top_bar()
        self._create_main_container()
        
        self.show_page('main_menu')
        
        self._process_queue()
    
    def _setup_styles(self):
        style = ttk.Style()
        style.theme_use('clam')
        
        style.configure('TFrame', background=COLORS['bg_dark'])
        style.configure('TLabel', background=COLORS['bg_dark'], foreground=COLORS['text'], font=FONTS['normal'])
        style.configure('Title.TLabel', font=FONTS['title'], foreground=COLORS['gold'])
        style.configure('Heading.TLabel', font=FONTS['heading'], foreground=COLORS['text'])
        style.configure('Accent.TLabel', foreground=COLORS['accent'], font=FONTS['normal_bold'])
        
        style.configure('TButton', 
                       background=COLORS['bg_light'],
                       foreground='white',
                       font=FONTS['button_normal'],
                       borderwidth=0,
                       padding=10)
        style.map('TButton',
                 background=[('active', COLORS['accent_hover']), ('pressed', COLORS['accent'])])
        
        style.configure('Accent.TButton',
                       background=COLORS['accent'],
                       font=FONTS['button_large'],
                       padding=15)
        style.map('Accent.TButton',
                 background=[('active', COLORS['accent_hover'])])
        
        style.configure('Card.TFrame',
                       background=COLORS['bg_medium'],
                       relief='raised',
                       borderwidth=2)
        
        style.configure('Vertical.TScrollbar',
                       background=COLORS['bg_medium'],
                       troughcolor=COLORS['bg_dark'],
                       bordercolor=COLORS['bg_dark'],
                       arrowcolor=COLORS['text'])
    
    def _create_top_bar(self):
        self.top_bar = tk.Frame(self.root, bg=COLORS['bg_medium'], height=60)
        self.top_bar.pack(fill='x', side='top')
        self.top_bar.pack_propagate(False)
        
        self.title_label = tk.Label(
            self.top_bar, text="⚔️ 抽卡对战游戏 ⚔️",
            font=FONTS['game_title'],
            fg=COLORS['gold'], bg=COLORS['bg_medium']
        )
        self.title_label.place(relx=0.5, rely=0.5, anchor='center')
        
        self.resources_frame = tk.Frame(self.top_bar, bg=COLORS['bg_medium'])
        self.resources_frame.pack(side='right', padx=20)
        
        self.gems_label = tk.Label(
            self.resources_frame, text="💎 0",
            font=FONTS['heading'],
            fg=COLORS['success'], bg=COLORS['bg_medium']
        )
        self.gems_label.pack(side='left', padx=10)
        
        self.gold_label = tk.Label(
            self.resources_frame, text="🪙 0",
            font=FONTS['heading'],
            fg=COLORS['gold'], bg=COLORS['bg_medium']
        )
        self.gold_label.pack(side='left', padx=10)
        
        self.update_resources()
    
    def _create_main_container(self):
        self.main_container = tk.Frame(self.root, bg=COLORS['bg_dark'])
        self.main_container.pack(fill='both', expand=True, padx=20, pady=20)
    
    def update_resources(self):
        self.gems_label.config(text=f"💎 {self.player.gems:>6,}")
        self.gold_label.config(text=f"🪙 {self.player.gold:>6,}")
    
    def _back_to_menu(self):
        self.show_page('main_menu')
    
    def show_page(self, page_name):
        for widget in self.main_container.winfo_children():
            widget.destroy()
        
        self.current_page = page_name
        
        if page_name == 'main_menu':
            self._show_main_menu()
        elif page_name == 'gacha':
            self._show_gacha_page()
        elif page_name == 'team':
            self._show_team_page()
        elif page_name == 'battle':
            self._show_battle_select_page()
        elif page_name == 'collection':
            self._show_collection_page()
    
    def _show_main_menu(self):
        center_frame = tk.Frame(self.main_container, bg=COLORS['bg_dark'])
        center_frame.place(relx=0.5, rely=0.5, anchor='center')
        
        stats_frame = tk.Frame(center_frame, bg=COLORS['bg_medium'])
        stats_frame.pack(fill='x', pady=20)
        
        tk.Label(stats_frame, text=f"📊 战斗记录: {self.player.wins}胜 / {self.player.battles_fought}战",
                font=FONTS['heading'], fg=COLORS['text'], bg=COLORS['bg_medium']).pack(pady=10)
        
        char_count = len(self.player.characters)
        team_count = len(self.player.team)
        tk.Label(stats_frame, text=f"🎴 角色: {char_count}个 | 队伍: {team_count}/{MAX_TEAM_SIZE}",
                font=FONTS['normal'], fg=COLORS['text_dark'], bg=COLORS['bg_medium']).pack(pady=5)
        
        buttons_frame = tk.Frame(center_frame, bg=COLORS['bg_dark'])
        buttons_frame.pack(pady=30)
        
        buttons = [
            ("🎰 抽卡系统", 'gacha', COLORS['accent']),
            ("👥 队伍管理", 'team', COLORS['player_blue']),
            ("⚔️ 开始战斗", 'battle', COLORS['error']),
            ("📚 角色收藏", 'collection', COLORS['success']),
        ]
        
        for i, (text, page, color) in enumerate(buttons):
            btn = tk.Button(
                buttons_frame,
                text=text,
                font=FONTS['button_large'],
                bg=color,
                fg='white',
                activebackground=COLORS['accent_hover'],
                activeforeground='white',
                width=18,
                height=2,
                relief='flat',
                cursor='hand2',
                command=lambda p=page: self.show_page(p)
            )
            btn.grid(row=i, column=0, pady=10)
        
        back_btn = tk.Button(
            center_frame,
            text="💾 保存并退出",
            font=FONTS['normal'],
            bg=COLORS['bg_medium'],
            fg=COLORS['text'],
            width=20,
            relief='flat',
            cursor='hand2',
            command=self._save_and_exit
        )
        back_btn.pack(pady=20)
    
    def _save_and_exit(self):
        self.player.save()
        self.root.destroy()
    
    def _show_gacha_page(self):
        main_frame = tk.Frame(self.main_container, bg=COLORS['bg_dark'])
        main_frame.pack(fill='both', expand=True)
        
        info_frame = tk.Frame(main_frame, bg=COLORS['bg_medium'])
        info_frame.pack(fill='x', pady=(0, 10))
        
        tk.Label(info_frame, text="🎰 抽卡系统", font=FONTS['title'],
                fg=COLORS['gold'], bg=COLORS['bg_medium']).pack(pady=10)
        
        pity_frame = tk.Frame(info_frame, bg=COLORS['bg_medium'])
        pity_frame.pack(pady=5)
        
        pity_info = self.gacha.get_pity_info()
        tk.Label(pity_frame, text=pity_info, font=FONTS['normal'],
                fg=COLORS['text'], bg=COLORS['bg_medium'], justify='left').pack()
        
        results_container = tk.Frame(main_frame, bg=COLORS['bg_dark'])
        results_container.pack(fill='both', expand=True, pady=10)
        
        canvas = tk.Canvas(results_container, bg=COLORS['bg_dark'], highlightthickness=0)
        scrollbar = ttk.Scrollbar(results_container, orient='vertical', command=canvas.yview)
        scrollable_frame = tk.Frame(canvas, bg=COLORS['bg_dark'])
        
        scrollable_frame.bind(
            "<Configure>",
            lambda e: canvas.configure(scrollregion=canvas.bbox("all"))
        )
        
        canvas.create_window((0, 0), window=scrollable_frame, anchor='nw', width=1040)
        canvas.configure(yscrollcommand=scrollbar.set)
        
        canvas.pack(side='left', fill='both', expand=True)
        scrollbar.pack(side='right', fill='y')
        
        self.gacha_scroll_frame = scrollable_frame
        self.gacha_result_canvas = canvas
        
        self.gacha_msg_label = tk.Label(scrollable_frame, text="点击下方按钮进行抽卡！",
                                        font=FONTS['subtitle'], fg=COLORS['text_dark'], bg=COLORS['bg_dark'])
        self.gacha_msg_label.pack(pady=100)
        
        buttons_frame = tk.Frame(main_frame, bg=COLORS['bg_medium'])
        buttons_frame.pack(fill='x', pady=10)
        
        btn_container = tk.Frame(buttons_frame, bg=COLORS['bg_medium'])
        btn_container.pack(pady=15)
        
        tk.Button(
            btn_container,
            text=f"单抽 (💎 {SINGLE_PULL_COST})",
            font=FONTS['button_large'],
            bg=COLORS['player_blue'],
            fg='white',
            width=18,
            height=2,
            relief='flat',
            cursor='hand2',
            command=self._do_single_pull
        ).pack(side='left', padx=20)
        
        tk.Button(
            btn_container,
            text=f"十连抽 (💎 {TEN_PULL_COST})\n[保底SR以上]",
            font=FONTS['button_large'],
            bg=COLORS['accent'],
            fg='white',
            width=18,
            height=2,
            relief='flat',
            cursor='hand2',
            command=self._do_ten_pull
        ).pack(side='left', padx=20)
        
        back_frame = tk.Frame(main_frame, bg=COLORS['bg_dark'])
        back_frame.pack(pady=10)
        
        tk.Button(
            back_frame,
            text="← 返回主菜单",
            font=FONTS['normal'],
            bg=COLORS['bg_medium'],
            fg=COLORS['text'],
            width=15,
            relief='flat',
            cursor='hand2',
            command=self._back_to_menu
        ).pack()
    
    def _clear_gacha_results(self):
        for widget in self.gacha_scroll_frame.winfo_children():
            widget.destroy()
    
    def _do_single_pull(self):
        if self.player.gems < SINGLE_PULL_COST:
            messagebox.showwarning("宝石不足", f"需要 {SINGLE_PULL_COST} 宝石进行单抽！")
            return
        
        result, info = self.gacha.single_pull(self.player)
        self.update_resources()
        self.player.save()
        
        self._clear_gacha_results()
        
        card_frame = tk.Frame(self.gacha_scroll_frame, bg=COLORS['bg_dark'])
        card_frame.pack(pady=30)
        
        canvas = tk.Canvas(card_frame, bg=COLORS['bg_dark'], highlightthickness=0, width=180, height=220)
        canvas.pack()
        
        card = GachaCard(canvas, 20, 15, size=140)
        
        def reveal_single():
            if not card.revealed:
                card.reveal(result)
                info_label = tk.Label(card_frame, text=info,
                                     font=FONTS['normal'], fg=COLORS['text'], bg=COLORS['bg_dark'], justify='center')
                info_label.pack(pady=10)
        
        canvas.tag_bind(card.bg_id, '<Button-1>', lambda e: reveal_single())
        canvas.tag_bind(card.question_id, '<Button-1>', lambda e: reveal_single())
        
        self.root.after(1500, reveal_single)
    
    def _do_ten_pull(self):
        if self.player.gems < TEN_PULL_COST:
            messagebox.showwarning("宝石不足", f"需要 {TEN_PULL_COST} 宝石进行十连抽！")
            return
        
        results, info = self.gacha.ten_pull(self.player)
        self.update_resources()
        self.player.save()
        
        self._clear_gacha_results()
        
        self.ten_pull_cards = []
        self.revealed_count = 0
        self.ten_pull_results = results
        self.ten_pull_info = info
        
        card_size = 130
        spacing = 160
        cols = 5
        
        for row in range(2):
            row_frame = tk.Frame(self.gacha_scroll_frame, bg=COLORS['bg_dark'])
            row_frame.pack(pady=15)
            
            for col in range(cols):
                idx = row * cols + col
                if idx >= len(results):
                    continue
                
                char = results[idx]
                
                card_container = tk.Frame(row_frame, bg=COLORS['bg_dark'])
                card_container.pack(side='left', padx=10)
                
                canvas = tk.Canvas(card_container, bg=COLORS['bg_dark'], highlightthickness=0, 
                                   width=card_size + 20, height=card_size + 70)
                canvas.pack()
                
                card = GachaCard(canvas, 10, 10, size=card_size)
                card.character = char
                card.index = idx
                self.ten_pull_cards.append((card, canvas))
                
                def make_reveal_func(card_obj, canvas_obj, char_obj):
                    def reveal(event=None):
                        if not card_obj.revealed:
                            card_obj.reveal(char_obj)
                            self.revealed_count += 1
                            if self.revealed_count >= 10:
                                self._show_ten_pull_summary()
                    return reveal
                
                canvas.tag_bind(card.bg_id, '<Button-1>', make_reveal_func(card, canvas, char))
                canvas.tag_bind(card.question_id, '<Button-1>', make_reveal_func(card, canvas, char))
        
        hint_label = tk.Label(self.gacha_scroll_frame, text="💡 点击卡片揭晓角色（或等待自动揭晓）",
                              font=FONTS['normal'], fg=COLORS['text_dark'], bg=COLORS['bg_dark'])
        hint_label.pack(pady=10)
        
        def auto_reveal_all():
            for i, (card, canvas) in enumerate(self.ten_pull_cards):
                if not card.revealed:
                    self.root.after(300 * (i + 1), lambda c=card, ch=card.character: c.reveal(ch) if not c.revealed else None)
            self.root.after(4000, self._show_ten_pull_summary)
        
        self.root.after(2000, auto_reveal_all)
    
    def _show_ten_pull_summary(self):
        for widget in self.gacha_scroll_frame.winfo_children():
            if isinstance(widget, tk.Label) and "等待" in widget.cget('text'):
                widget.destroy()
        
        ssr_count = sum(1 for c in self.ten_pull_results if c.rarity == 'SSR')
        sr_count = sum(1 for c in self.ten_pull_results if c.rarity == 'SR')
        
        summary_text = f"📊 十连抽结果: SSR×{ssr_count} | SR×{sr_count}"
        
        summary_frame = tk.Frame(self.gacha_scroll_frame, bg=COLORS['bg_medium'])
        summary_frame.pack(pady=10, fill='x')
        
        tk.Label(summary_frame, text=summary_text,
                font=FONTS['heading'], fg=COLORS['gold'], bg=COLORS['bg_medium']).pack(pady=10)
        tk.Label(summary_frame, text=self.ten_pull_info,
                font=FONTS['normal'], fg=COLORS['text'], bg=COLORS['bg_medium'], justify='center').pack(pady=5)
    
    def _show_team_page(self):
        main_frame = tk.Frame(self.main_container, bg=COLORS['bg_dark'])
        main_frame.pack(fill='both', expand=True)
        
        top_frame = tk.Frame(main_frame, bg=COLORS['bg_dark'])
        top_frame.pack(fill='x', pady=10)
        
        tk.Label(top_frame, text="👥 队伍管理", font=FONTS['title'],
                fg=COLORS['gold'], bg=COLORS['bg_dark']).pack(side='left', padx=10)
        
        back_btn = tk.Button(
            top_frame,
            text="← 返回主菜单",
            font=FONTS['normal'],
            bg=COLORS['bg_medium'],
            fg=COLORS['text'],
            width=15,
            relief='flat',
            cursor='hand2',
            command=self._back_to_menu
        )
        back_btn.pack(side='right', padx=10)
        
        team_section = tk.Frame(main_frame, bg=COLORS['bg_medium'])
        team_section.pack(fill='x', pady=10)
        
        tk.Label(team_section, text=f"当前队伍 ({len(self.player.team)}/{MAX_TEAM_SIZE})  战力: {self.player.get_team_power()}",
                font=FONTS['heading'], fg=COLORS['text'], bg=COLORS['bg_medium']).pack(pady=10)
        
        self.team_display_frame = tk.Frame(team_section, bg=COLORS['bg_medium'])
        self.team_display_frame.pack(pady=10, padx=20)
        
        self._refresh_team_display()
        
        char_section = tk.Frame(main_frame, bg=COLORS['bg_dark'])
        char_section.pack(fill='both', expand=True, pady=10)
        
        tk.Label(char_section, text="可用角色（点击添加到队伍）",
                font=FONTS['heading'], fg=COLORS['text'], bg=COLORS['bg_dark']).pack(anchor='w', pady=5)
        
        char_container = tk.Frame(char_section, bg=COLORS['bg_medium'])
        char_container.pack(fill='both', expand=True)
        
        canvas = tk.Canvas(char_container, bg=COLORS['bg_medium'], highlightthickness=0)
        scrollbar = ttk.Scrollbar(char_container, orient='vertical', command=canvas.yview)
        self.char_scroll_frame = tk.Frame(canvas, bg=COLORS['bg_medium'])
        
        self.char_scroll_frame.bind(
            "<Configure>",
            lambda e: canvas.configure(scrollregion=canvas.bbox("all"))
        )
        
        canvas.create_window((0, 0), window=self.char_scroll_frame, anchor='nw', width=1040)
        canvas.configure(yscrollcommand=scrollbar.set)
        
        canvas.pack(side='left', fill='both', expand=True)
        scrollbar.pack(side='right', fill='y')
        
        self._refresh_chars_display()
    
    def _refresh_team_display(self):
        for widget in self.team_display_frame.winfo_children():
            widget.destroy()
        
        if not self.player.team:
            tk.Label(self.team_display_frame, text="队伍为空，请从下方选择角色添加",
                    font=FONTS['normal'], fg=COLORS['text_dark'], bg=COLORS['bg_medium']).pack()
            return
        
        for idx, char in enumerate(self.player.team):
            card_frame = tk.Frame(self.team_display_frame, bg=COLORS['bg_dark'], 
                                  highlightbackground=RARITY_COLORS.get(char.rarity, COLORS['text']),
                                  highlightthickness=2)
            card_frame.pack(side='left', padx=15, pady=5)
            
            tk.Label(card_frame, text=f"[{RARITY_NAMES.get(char.rarity, char.rarity)}]",
                    font=FONTS['small'], fg=RARITY_COLORS.get(char.rarity, COLORS['text']),
                    bg=COLORS['bg_dark']).pack(pady=2)
            tk.Label(card_frame, text=char.name,
                    font=FONTS['heading'], fg='white', bg=COLORS['bg_dark']).pack(pady=2)
            tk.Label(card_frame, text=f"HP:{char.max_hp} ATK:{char.atk} DEF:{char.defense} SPD:{char.speed}",
                    font=FONTS['small'], fg=COLORS['text'], bg=COLORS['bg_dark']).pack(pady=2)
            tk.Label(card_frame, text=f"技能: {char.skill_name}",
                    font=FONTS['small'], fg=COLORS['text_dark'], bg=COLORS['bg_dark']).pack(pady=2)
            
            def make_remove_func(i):
                def remove():
                    self._remove_from_team(i)
                return remove
            
            tk.Button(
                card_frame,
                text="移除",
                font=FONTS['small'],
                bg=COLORS['error'],
                fg='white',
                relief='flat',
                cursor='hand2',
                command=make_remove_func(idx)
            ).pack(pady=5)
    
    def _refresh_chars_display(self):
        for widget in self.char_scroll_frame.winfo_children():
            widget.destroy()
        
        available = self.player.get_available_for_team()
        if not available:
            if self.player.characters:
                tk.Label(self.char_scroll_frame, text="所有角色都已在队伍中",
                        font=FONTS['normal'], fg=COLORS['text_dark'], bg=COLORS['bg_medium']).pack(pady=20)
            else:
                tk.Label(self.char_scroll_frame, text="还没有角色，快去抽卡吧！",
                        font=FONTS['normal'], fg=COLORS['text_dark'], bg=COLORS['bg_medium']).pack(pady=20)
            return
        
        rarity_order = ['SSR', 'SR', 'R', 'N']
        sorted_chars = sorted(available, key=lambda c: rarity_order.index(c.rarity))
        
        cols = 4
        for idx, char in enumerate(sorted_chars):
            row = idx // cols
            col = idx % cols
            
            card_frame = tk.Frame(self.char_scroll_frame, bg=COLORS['bg_dark'],
                                  highlightbackground=RARITY_COLORS.get(char.rarity, COLORS['text']),
                                  highlightthickness=2)
            card_frame.grid(row=row, column=col, padx=15, pady=10, sticky='nsew')
            
            tk.Label(card_frame, text=f"[{RARITY_NAMES.get(char.rarity, char.rarity)}]",
                    font=FONTS['small'], fg=RARITY_COLORS.get(char.rarity, COLORS['text']),
                    bg=COLORS['bg_dark']).pack(pady=2)
            tk.Label(card_frame, text=char.name,
                    font=FONTS['heading'], fg='white', bg=COLORS['bg_dark']).pack(pady=2)
            tk.Label(card_frame, text=f"HP:{char.max_hp} ATK:{char.atk} DEF:{char.defense} SPD:{char.speed}",
                    font=FONTS['small'], fg=COLORS['text'], bg=COLORS['bg_dark']).pack(pady=2)
            
            if len(self.player.team) < MAX_TEAM_SIZE:
                def make_add_func(c):
                    def add():
                        self._add_to_team(c)
                    return add
                
                tk.Button(
                    card_frame,
                    text="添加到队伍",
                    font=FONTS['small'],
                    bg=COLORS['success'],
                    fg='white',
                    relief='flat',
                    cursor='hand2',
                    command=make_add_func(char)
                ).pack(pady=5)
            else:
                tk.Label(card_frame, text="队伍已满",
                        font=FONTS['small'], fg=COLORS['text_dark'], bg=COLORS['bg_dark']).pack(pady=5)
        
        for i in range(cols):
            self.char_scroll_frame.grid_columnconfigure(i, weight=1)
    
    def _add_to_team(self, char):
        success, msg = self.player.add_to_team(char)
        if success:
            self.player.save()
            self._refresh_team_display()
            self._refresh_chars_display()
    
    def _remove_from_team(self, idx):
        success, msg = self.player.remove_from_team(idx)
        if success:
            self.player.save()
            self._refresh_team_display()
            self._refresh_chars_display()
    
    def _show_battle_select_page(self):
        main_frame = tk.Frame(self.main_container, bg=COLORS['bg_dark'])
        main_frame.pack(fill='both', expand=True)
        
        top_frame = tk.Frame(main_frame, bg=COLORS['bg_dark'])
        top_frame.pack(fill='x', pady=10)
        
        tk.Label(top_frame, text="⚔️ 选择战斗", font=FONTS['title'],
                fg=COLORS['gold'], bg=COLORS['bg_dark']).pack(side='left', padx=10)
        
        back_btn = tk.Button(
            top_frame,
            text="← 返回主菜单",
            font=FONTS['normal'],
            bg=COLORS['bg_medium'],
            fg=COLORS['text'],
            width=15,
            relief='flat',
            cursor='hand2',
            command=self._back_to_menu
        )
        back_btn.pack(side='right', padx=10)
        
        if not self.player.team:
            tk.Label(main_frame, text="请先组建队伍！", font=FONTS['heading'],
                    fg=COLORS['warning'], bg=COLORS['bg_dark']).pack(pady=50)
            
            tk.Button(
                main_frame,
                text="前往队伍管理",
                font=FONTS['button_large'],
                bg=COLORS['player_blue'],
                fg='white',
                width=20,
                relief='flat',
                cursor='hand2',
                command=lambda: self.show_page('team')
            ).pack(pady=20)
            return
        
        team_info = tk.Frame(main_frame, bg=COLORS['bg_medium'])
        team_info.pack(fill='x', pady=10)
        
        tk.Label(team_info, text=f"当前队伍战力: {self.player.get_team_power()}",
                font=FONTS['heading'], fg=COLORS['text'], bg=COLORS['bg_medium']).pack(pady=10)
        
        team_chars_frame = tk.Frame(team_info, bg=COLORS['bg_medium'])
        team_chars_frame.pack(pady=5)
        for char in self.player.team:
            tk.Label(team_chars_frame, text=f"{char.name} ",
                    font=FONTS['normal'], fg=RARITY_COLORS.get(char.rarity, COLORS['text']),
                    bg=COLORS['bg_medium']).pack(side='left', padx=5)
        
        diff_frame = tk.Frame(main_frame, bg=COLORS['bg_dark'])
        diff_frame.pack(pady=30)
        
        tk.Label(diff_frame, text="选择难度:", font=FONTS['heading'],
                fg=COLORS['text'], bg=COLORS['bg_dark']).pack(pady=10)
        
        buttons_container = tk.Frame(diff_frame, bg=COLORS['bg_dark'])
        buttons_container.pack()
        
        for difficulty, info in DIFFICULTY_DISPLAY.items():
            btn_frame = tk.Frame(buttons_container, bg=COLORS['bg_medium'],
                                 highlightbackground=info['color'], highlightthickness=3)
            btn_frame.pack(side='left', padx=20, pady=10)
            
            tk.Label(btn_frame, text=info['name'],
                    font=FONTS['title'], fg=info['color'], bg=COLORS['bg_medium']).pack(pady=10)
            tk.Label(btn_frame, text=f"推荐战力: {info['rec_power']}+",
                    font=FONTS['normal'], fg=COLORS['text_dark'], bg=COLORS['bg_medium']).pack(pady=5)
            
            def make_start_func(d):
                def start():
                    self._start_battle(d)
                return start
            
            tk.Button(
                btn_frame,
                text="开始战斗",
                font=FONTS['button_large'],
                bg=info['color'],
                fg='white',
                width=12,
                relief='flat',
                cursor='hand2',
                command=make_start_func(difficulty)
            ).pack(pady=15)
    
    def _start_battle(self, difficulty):
        level = 2 if difficulty == 'boss' else 1
        self._show_battle_page(difficulty, level)
    
    def _show_battle_page(self, difficulty, level):
        for widget in self.main_container.winfo_children():
            widget.destroy()
        
        battle_frame = tk.Frame(self.main_container, bg=COLORS['bg_dark'])
        battle_frame.pack(fill='both', expand=True)
        
        top_frame = tk.Frame(battle_frame, bg=COLORS['bg_medium'])
        top_frame.pack(fill='x', pady=5)
        
        self.battle_turn_label = tk.Label(top_frame, text="战斗准备中...",
                                          font=FONTS['heading'], fg=COLORS['gold'], bg=COLORS['bg_medium'])
        self.battle_turn_label.pack(pady=10)
        
        canvas_frame = tk.Frame(battle_frame, bg=COLORS['bg_dark'])
        canvas_frame.pack(fill='both', expand=True, pady=5)
        
        self.battle_canvas = tk.Canvas(canvas_frame, bg=COLORS['bg_dark'], highlightthickness=0)
        self.battle_canvas.pack(fill='both', expand=True)
        
        log_frame = tk.Frame(battle_frame, bg=COLORS['bg_medium'])
        log_frame.pack(fill='x', pady=5)
        
        tk.Label(log_frame, text="📜 战斗日志", font=FONTS['heading'],
                fg=COLORS['text'], bg=COLORS['bg_medium']).pack(anchor='w', padx=10, pady=5)
        
        log_container = tk.Frame(log_frame, bg=COLORS['bg_dark'])
        log_container.pack(fill='x', padx=10, pady=5)
        
        self.battle_log = tk.Text(log_container, bg=COLORS['bg_dark'], fg=COLORS['text'],
                                   font=FONTS['small'], height=6, relief='flat', wrap='word')
        scrollbar = ttk.Scrollbar(log_container, orient='vertical', command=self.battle_log.yview)
        self.battle_log.configure(yscrollcommand=scrollbar.set)
        
        self.battle_log.pack(side='left', fill='both', expand=True)
        scrollbar.pack(side='right', fill='y')
        
        self.battle_log.tag_configure('player', foreground=COLORS['player_blue'])
        self.battle_log.tag_configure('enemy', foreground=COLORS['enemy_red'])
        self.battle_log.tag_configure('crit', foreground=COLORS['gold'])
        self.battle_log.tag_configure('effect', foreground=COLORS['accent'])
        self.battle_log.tag_configure('info', foreground=COLORS['text_dark'])
        self.battle_log.tag_configure('win', foreground=COLORS['success'])
        self.battle_log.tag_configure('lose', foreground=COLORS['error'])
        
        self.battle_system = BattleSystem()
        
        battle_thread = threading.Thread(
            target=self._run_battle_thread,
            args=(difficulty, level),
            daemon=True
        )
        battle_thread.start()
    
    def _log_message(self, message, tags=None):
        self.message_queue.put(('log', (message, tags)))
    
    def _run_battle_thread(self, difficulty, level):
        try:
            from config import ENEMY_TEMPLATE
            
            self.battle_system.turn = 0
            self.battle_system.battle_log = []
            self.battle_system.is_skill_turn = {}
            
            self.battle_system.player_team = [copy.deepcopy(char) for char in self.player.team]
            for char in self.battle_system.player_team:
                char.current_hp = char.max_hp
                char.buffs = []
                char.debuffs = []
                self.battle_system.is_skill_turn[char.id] = True
            
            enemy_template = ENEMY_TEMPLATE[difficulty]
            self.battle_system.enemy_team = []
            for template in enemy_template:
                if len(self.battle_system.enemy_team) < len(self.battle_system.player_team) + 1:
                    enemy = type('Enemy', (), {
                        'name': template['name'],
                        'max_hp': int(template['hp'] * (1 + (level - 1) * 0.2)),
                        'current_hp': int(template['hp'] * (1 + (level - 1) * 0.2)),
                        'atk': int(template['atk'] * (1 + (level - 1) * 0.15)),
                        'defense': int(template['defense'] * (1 + (level - 1) * 0.1)),
                        'speed': template['speed'],
                        'crit_rate': template['crit_rate'],
                        'crit_damage': template['crit_damage'],
                        'level': level,
                        'rarity': 'N',
                        'buffs': [],
                        'debuffs': [],
                        'is_alive': lambda self: self.current_hp > 0,
                        'take_damage': lambda self, d: setattr(self, 'current_hp', max(0, self.current_hp - d)),
                        'process_turn_start': lambda self: None
                    })()
                    enemy.current_hp = enemy.max_hp
                    self.battle_system.enemy_team.append(enemy)
            
            self._log_message(f"\n{'='*60}", 'info')
            self._log_message(f"⚔️  战斗开始  -  {DIFFICULTY_DISPLAY[difficulty]['name']} Lv.{level}", 'info')
            self._log_message('='*60, 'info')
            self.message_queue.put(('update_display', None))
            
            time.sleep(1)
            
            result = self._battle_loop_with_delay()
            
            if result == 'player_win':
                gems_reward = 200
                gold_reward = 500
                self._log_message(f"\n{'='*60}", 'info')
                self._log_message("🎉  胜利！", 'win')
                self._log_message(f"获得 {gems_reward} 宝石, {gold_reward} 金币", 'win')
                self._log_message('='*60, 'info')
                self.player.wins += 1
            else:
                gems_reward = 50
                gold_reward = 100
                self._log_message(f"\n{'='*60}", 'info')
                self._log_message("💀  战败...", 'lose')
                self._log_message(f"获得 {gems_reward} 宝石, {gold_reward} 金币", 'lose')
                self._log_message('='*60, 'info')
            
            self.player.gems += gems_reward
            self.player.gold += gold_reward
            self.player.battles_fought += 1
            self.player.save()
            
            self.message_queue.put(('update_display', None))
            self.message_queue.put(('battle_end', result))
            
        except Exception as e:
            import traceback
            self._log_message(f"错误: {e}", 'lose')
            traceback.print_exc()
    
    def _battle_loop_with_delay(self):
        import random
        
        while True:
            self.battle_system.turn += 1
            
            self._log_message(f"\n{'='*60}", 'info')
            self._log_message(f"第 {self.battle_system.turn} 回合", 'info')
            self._log_message('='*60, 'info')
            
            self._log_message(f"\n【我方队伍】", 'player')
            for char in self.battle_system.player_team:
                status = "存活" if char.is_alive() else "阵亡"
                hp_bar = '█' * (char.current_hp // char.max_hp * 10) if char.max_hp > 0 else ''
                self._log_message(f"  {char.name} | HP: {char.current_hp}/{char.max_hp} | {status}", 'player')
            
            self._log_message(f"\n【敌方队伍】", 'enemy')
            for enemy in self.battle_system.enemy_team:
                status = "存活" if enemy.is_alive() else "阵亡"
                self._log_message(f"  {enemy.name} | HP: {enemy.current_hp}/{enemy.max_hp} | {status}", 'enemy')
            
            self._log_message(f"\n{'-'*60}", 'info')
            self.message_queue.put(('update_display', None))
            self.message_queue.put(('update_turn', f"第 {self.battle_system.turn} 回合"))
            time.sleep(1)
            
            all_units = [(char, 'player') for char in self.battle_system.player_team if char.is_alive()]
            all_units += [(enemy, 'enemy') for enemy in self.battle_system.enemy_team if enemy.is_alive()]
            all_units.sort(key=lambda x: x[0].speed, reverse=True)
            
            for unit, unit_type in all_units:
                if unit_type == 'player':
                    self._player_turn(unit)
                else:
                    self._enemy_turn(unit)
                
                time.sleep(0.7)
                self.message_queue.put(('update_display', None))
                
                player_alive = any(c.is_alive() for c in self.battle_system.player_team)
                enemy_alive = any(e.is_alive() for e in self.battle_system.enemy_team)
                
                if not player_alive:
                    return 'enemy_win'
                if not enemy_alive:
                    return 'player_win'
    
    def _player_turn(self, character):
        import random
        
        if hasattr(character, 'process_turn_start'):
            character.process_turn_start()
        
        if not character.is_alive():
            return
        
        is_stunned = any(d.get('type') == 'stun' for d in getattr(character, 'debuffs', []))
        if is_stunned:
            self._log_message(f"  {character.name} 处于眩晕状态，无法行动", 'effect')
            return
        
        alive_enemies = [e for e in self.battle_system.enemy_team if e.is_alive()]
        if not alive_enemies:
            return
        
        target = alive_enemies[0]
        
        if self.battle_system.is_skill_turn.get(character.id, True):
            skill_mult = character.skill_damage
            skill_name = character.skill_name
            
            base_damage = character.atk * skill_mult
            is_crit = random.random() < character.crit_rate
            if is_crit:
                base_damage *= character.crit_damage
            
            defense = target.defense
            reduction = defense / (defense + 100)
            damage = max(1, int(base_damage * (1 - reduction)))
            
            target.take_damage(damage)
            
            if is_crit:
                self._log_message(f"  {character.name} 使用 【{skill_name}】 对 {target.name} 造成 {damage} 点伤害 [暴击!]", 'crit')
            else:
                self._log_message(f"  {character.name} 使用 【{skill_name}】 对 {target.name} 造成 {damage} 点伤害", 'player')
            
            if '眩晕' in character.skill_effect:
                if random.random() < 0.5:
                    if not hasattr(target, 'debuffs'):
                        target.debuffs = []
                    target.debuffs.append({'type': 'stun', 'duration': 1})
                    self._log_message(f"  ✦ {target.name} 被眩晕了！", 'effect')
            
            if '降低目标速度' in character.skill_effect:
                if not hasattr(target, 'debuffs'):
                    target.debuffs = []
                if '50%' in character.skill_effect:
                    target.debuffs.append({'type': 'speed', 'value': 0.5, 'duration': 2})
                    self._log_message(f"  ✦ {target.name} 速度降低50%，持续2回合！", 'effect')
                else:
                    target.debuffs.append({'type': 'speed', 'value': 0.3, 'duration': 1})
                    self._log_message(f"  ✦ {target.name} 速度降低30%，持续1回合！", 'effect')
            
            if '防御提升' in character.skill_effect:
                if not hasattr(character, 'buffs'):
                    character.buffs = []
                character.buffs.append({'type': 'defense', 'value': 0.5, 'duration': 1})
                self._log_message(f"  ✦ {character.name} 防御提升50%，持续1回合！", 'effect')
            
            self.battle_system.is_skill_turn[character.id] = False
        else:
            base_damage = character.atk
            is_crit = random.random() < character.crit_rate
            if is_crit:
                base_damage *= character.crit_damage
            
            defense = target.defense
            reduction = defense / (defense + 100)
            damage = max(1, int(base_damage * (1 - reduction)))
            
            target.take_damage(damage)
            
            if is_crit:
                self._log_message(f"  {character.name} 攻击 {target.name}，造成 {damage} 点伤害 [暴击!]", 'crit')
            else:
                self._log_message(f"  {character.name} 攻击 {target.name}，造成 {damage} 点伤害", 'player')
            self.battle_system.is_skill_turn[character.id] = True
        
        if not target.is_alive():
            self._log_message(f"  ✦ {target.name} 被击败了！", 'effect')
    
    def _enemy_turn(self, enemy):
        import random
        
        if not enemy.is_alive():
            return
        
        alive_players = [c for c in self.battle_system.player_team if c.is_alive()]
        if not alive_players:
            return
        
        target = alive_players[0]
        
        if random.random() < 0.3:
            skill_mult = 1.5
            skill_name = "重击"
            
            base_damage = enemy.atk * skill_mult
            is_crit = random.random() < enemy.crit_rate
            if is_crit:
                base_damage *= enemy.crit_damage
            
            defense = target.defense
            reduction = defense / (defense + 100)
            damage = max(1, int(base_damage * (1 - reduction)))
            
            target.take_damage(damage)
            
            if is_crit:
                self._log_message(f"  {enemy.name} 使用 【{skill_name}】 对 {target.name} 造成 {damage} 点伤害 [暴击!]", 'crit')
            else:
                self._log_message(f"  {enemy.name} 使用 【{skill_name}】 对 {target.name} 造成 {damage} 点伤害", 'enemy')
        else:
            base_damage = enemy.atk
            is_crit = random.random() < enemy.crit_rate
            if is_crit:
                base_damage *= enemy.crit_damage
            
            defense = target.defense
            reduction = defense / (defense + 100)
            damage = max(1, int(base_damage * (1 - reduction)))
            
            target.take_damage(damage)
            
            if is_crit:
                self._log_message(f"  {enemy.name} 攻击 {target.name}，造成 {damage} 点伤害 [暴击!]", 'crit')
            else:
                self._log_message(f"  {enemy.name} 攻击 {target.name}，造成 {damage} 点伤害", 'enemy')
        
        if not target.is_alive():
            self._log_message(f"  ✦ {target.name} 被击败了！", 'effect')
    
    def _update_battle_display(self):
        self.battle_canvas.delete('all')
        
        width = self.battle_canvas.winfo_width()
        height = self.battle_canvas.winfo_height()
        
        if width < 100:
            width = 1060
            height = 400
        
        self.battle_canvas.create_text(width/2, 20, text="VS",
                                        fill=COLORS['gold'], font=FONTS['title'])
        
        self.battle_canvas.create_text(80, 50, text="【我方】",
                                        fill=COLORS['player_blue'], font=FONTS['heading'])
        
        card_size = 100
        spacing = 130
        start_x = 50
        
        for i, char in enumerate(self.battle_system.player_team):
            x = start_x + i * spacing
            y = 80
            
            rarity_color = RARITY_COLORS.get(char.rarity, COLORS['text_dark'])
            if not char.is_alive():
                rarity_color = COLORS['text_dark']
            
            bg = RoundedWidget.create_rounded_rect(
                self.battle_canvas, x, y, x + card_size, y + card_size + 55,
                radius=10, fill=COLORS['bg_medium'], outline=rarity_color, width=2
            )
            
            self.battle_canvas.create_text(
                x + card_size/2, y + 12,
                text=char.name, fill='white', font=FONTS['normal']
            )
            
            self.battle_canvas.create_text(
                x + card_size/2, y + 45,
                text=f"ATK:{char.atk}\nDEF:{char.defense}",
                fill=COLORS['text'], font=FONTS['small'], justify='center'
            )
            
            hp_percent = char.current_hp / char.max_hp if char.max_hp > 0 else 0
            hp_color = COLORS['hp_green'] if hp_percent > 0.5 else (COLORS['hp_yellow'] if hp_percent > 0.25 else COLORS['hp_red'])
            
            self.battle_canvas.create_rectangle(
                x + 10, y + card_size,
                x + card_size - 10, y + card_size + 15,
                fill=COLORS['bg_dark'], outline=''
            )
            
            hp_width = max(0, (card_size - 20) * hp_percent)
            self.battle_canvas.create_rectangle(
                x + 10, y + card_size,
                x + 10 + hp_width, y + card_size + 15,
                fill=hp_color, outline=''
            )
            
            self.battle_canvas.create_text(
                x + card_size/2, y + card_size + 38,
                text=f"{max(0, char.current_hp)}/{char.max_hp}",
                fill=COLORS['text'], font=FONTS['small']
            )
            
            if not char.is_alive():
                self.battle_canvas.create_text(
                    x + card_size/2, y + card_size/2,
                    text="💀", font=('Microsoft YaHei UI', 24)
                )
        
        enemy_start_x = width - 500
        self.battle_canvas.create_text(width - 80, 50, text="【敌方】",
                                        fill=COLORS['enemy_red'], font=FONTS['heading'])
        
        for i, enemy in enumerate(self.battle_system.enemy_team):
            x = enemy_start_x + i * spacing
            y = 80
            
            enemy_color = COLORS['enemy_red'] if enemy.is_alive() else COLORS['text_dark']
            
            bg = RoundedWidget.create_rounded_rect(
                self.battle_canvas, x, y, x + card_size, y + card_size + 55,
                radius=10, fill=COLORS['bg_medium'], outline=enemy_color, width=2
            )
            
            self.battle_canvas.create_text(
                x + card_size/2, y + 12,
                text=enemy.name, fill='white', font=FONTS['normal']
            )
            
            self.battle_canvas.create_text(
                x + card_size/2, y + 35,
                text=f"Lv.{getattr(enemy, 'level', 1)}",
                fill=COLORS['text_dark'], font=FONTS['small']
            )
            
            self.battle_canvas.create_text(
                x + card_size/2, y + 55,
                text=f"ATK:{enemy.atk}\nDEF:{enemy.defense}",
                fill=COLORS['text'], font=FONTS['small'], justify='center'
            )
            
            hp_percent = enemy.current_hp / enemy.max_hp if enemy.max_hp > 0 else 0
            hp_color = COLORS['hp_green'] if hp_percent > 0.5 else (COLORS['hp_yellow'] if hp_percent > 0.25 else COLORS['hp_red'])
            
            self.battle_canvas.create_rectangle(
                x + 10, y + card_size,
                x + card_size - 10, y + card_size + 15,
                fill=COLORS['bg_dark'], outline=''
            )
            
            hp_width = max(0, (card_size - 20) * hp_percent)
            self.battle_canvas.create_rectangle(
                x + 10, y + card_size,
                x + 10 + hp_width, y + card_size + 15,
                fill=hp_color, outline=''
            )
            
            self.battle_canvas.create_text(
                x + card_size/2, y + card_size + 38,
                text=f"{max(0, enemy.current_hp)}/{enemy.max_hp}",
                fill=COLORS['text'], font=FONTS['small']
            )
            
            if not enemy.is_alive():
                self.battle_canvas.create_text(
                    x + card_size/2, y + card_size/2,
                    text="💀", font=('Microsoft YaHei UI', 24)
                )
    
    def _show_battle_end(self, result):
        for widget in self.main_container.winfo_children():
            widget.destroy()
        
        end_frame = tk.Frame(self.main_container, bg=COLORS['bg_dark'])
        end_frame.place(relx=0.5, rely=0.5, anchor='center')
        
        if result == 'player_win':
            result_text = "🎉 胜利！🎉"
            result_color = COLORS['success']
        else:
            result_text = "💀 战败... 💀"
            result_color = COLORS['error']
        
        tk.Label(end_frame, text=result_text, font=FONTS['title'],
                fg=result_color, bg=COLORS['bg_dark']).pack(pady=30)
        
        stats_frame = tk.Frame(end_frame, bg=COLORS['bg_medium'])
        stats_frame.pack(pady=20)
        
        tk.Label(stats_frame, text=f"战斗记录: {self.player.wins}胜 / {self.player.battles_fought}战",
                font=FONTS['heading'], fg=COLORS['text'], bg=COLORS['bg_medium']).pack(pady=15)
        
        tk.Label(stats_frame, text=f"💎 宝石: {self.player.gems:,}  |  🪙 金币: {self.player.gold:,}",
                font=FONTS['normal'], fg=COLORS['gold'], bg=COLORS['bg_medium']).pack(pady=10)
        
        self.update_resources()
        
        btn_frame = tk.Frame(end_frame, bg=COLORS['bg_dark'])
        btn_frame.pack(pady=30)
        
        tk.Button(
            btn_frame,
            text="再次战斗",
            font=FONTS['button_large'],
            bg=COLORS['accent'],
            fg='white',
            width=15,
            relief='flat',
            cursor='hand2',
            command=lambda: self.show_page('battle')
        ).pack(side='left', padx=20)
        
        tk.Button(
            btn_frame,
            text="返回主菜单",
            font=FONTS['button_large'],
            bg=COLORS['bg_light'],
            fg='white',
            width=15,
            relief='flat',
            cursor='hand2',
            command=self._back_to_menu
        ).pack(side='left', padx=20)
    
    def _process_queue(self):
        try:
            while True:
                msg_type, data = self.message_queue.get_nowait()
                
                if msg_type == 'log':
                    message, tags = data
                    if tags:
                        self.battle_log.insert('end', message + '\n', tags)
                    else:
                        self.battle_log.insert('end', message + '\n')
                    self.battle_log.see('end')
                elif msg_type == 'update_display':
                    self._update_battle_display()
                    self.update_resources()
                elif msg_type == 'update_turn':
                    self.battle_turn_label.config(text=data)
                elif msg_type == 'battle_end':
                    self._show_battle_end(data)
        except queue.Empty:
            pass
        
        self.root.after(100, self._process_queue)
    
    def _show_collection_page(self):
        main_frame = tk.Frame(self.main_container, bg=COLORS['bg_dark'])
        main_frame.pack(fill='both', expand=True)
        
        top_frame = tk.Frame(main_frame, bg=COLORS['bg_dark'])
        top_frame.pack(fill='x', pady=10)
        
        tk.Label(top_frame, text="📚 角色收藏", font=FONTS['title'],
                fg=COLORS['gold'], bg=COLORS['bg_dark']).pack(side='left', padx=10)
        
        back_btn = tk.Button(
            top_frame,
            text="← 返回主菜单",
            font=FONTS['normal'],
            bg=COLORS['bg_medium'],
            fg=COLORS['text'],
            width=15,
            relief='flat',
            cursor='hand2',
            command=self._back_to_menu
        )
        back_btn.pack(side='right', padx=10)
        
        stats_frame = tk.Frame(main_frame, bg=COLORS['bg_medium'])
        stats_frame.pack(fill='x', pady=10)
        
        total = len(self.player.characters)
        ssr = len(self.player.get_characters_by_rarity('SSR'))
        sr = len(self.player.get_characters_by_rarity('SR'))
        r = len(self.player.get_characters_by_rarity('R'))
        n = len(self.player.get_characters_by_rarity('N'))
        
        stats_text = f"总计: {total} 个角色"
        detail_text = f"SSR: {ssr}  |  SR: {sr}  |  R: {r}  |  N: {n}"
        
        tk.Label(stats_frame, text=stats_text, font=FONTS['heading'],
                fg=COLORS['text'], bg=COLORS['bg_medium']).pack(pady=10)
        tk.Label(stats_frame, text=detail_text, font=FONTS['normal'],
                fg=COLORS['text_dark'], bg=COLORS['bg_medium']).pack(pady=5)
        
        if not self.player.characters:
            tk.Label(main_frame, text="还没有角色，快去抽卡吧！",
                    font=FONTS['subtitle'], fg=COLORS['text_dark'], bg=COLORS['bg_dark']).pack(pady=50)
        else:
            container = tk.Frame(main_frame, bg=COLORS['bg_medium'])
            container.pack(fill='both', expand=True)
            
            canvas = tk.Canvas(container, bg=COLORS['bg_medium'], highlightthickness=0)
            scrollbar = ttk.Scrollbar(container, orient='vertical', command=canvas.yview)
            scroll_frame = tk.Frame(canvas, bg=COLORS['bg_medium'])
            
            scroll_frame.bind(
                "<Configure>",
                lambda e: canvas.configure(scrollregion=canvas.bbox("all"))
            )
            
            canvas.create_window((0, 0), window=scroll_frame, anchor='nw', width=1040)
            canvas.configure(yscrollcommand=scrollbar.set)
            
            canvas.pack(side='left', fill='both', expand=True)
            scrollbar.pack(side='right', fill='y')
            
            rarity_order = ['SSR', 'SR', 'R', 'N']
            sorted_chars = sorted(self.player.characters, key=lambda c: rarity_order.index(c.rarity))
            
            cols = 4
            for idx, char in enumerate(sorted_chars):
                row = idx // cols
                col = idx % cols
                
                card_frame = tk.Frame(scroll_frame, bg=COLORS['bg_dark'],
                                      highlightbackground=RARITY_COLORS.get(char.rarity, COLORS['text']),
                                      highlightthickness=3)
                card_frame.grid(row=row, column=col, padx=20, pady=15, sticky='nsew')
                
                rarity_frame = tk.Frame(card_frame, bg=RARITY_COLORS.get(char.rarity, COLORS['text']))
                rarity_frame.pack(fill='x')
                tk.Label(rarity_frame, text=f"[{RARITY_NAMES.get(char.rarity, char.rarity)}]",
                        font=FONTS['small'], fg='white',
                        bg=RARITY_COLORS.get(char.rarity, COLORS['text'])).pack(pady=3)
                
                tk.Label(card_frame, text=char.name,
                        font=FONTS['heading'], fg='white', bg=COLORS['bg_dark']).pack(pady=8)
                
                stats_inner = tk.Frame(card_frame, bg=COLORS['bg_dark'])
                stats_inner.pack(pady=5)
                tk.Label(stats_inner, text=f"HP: {char.max_hp}",
                        font=FONTS['normal'], fg=COLORS['hp_green'], bg=COLORS['bg_dark']).grid(row=0, column=0, padx=10)
                tk.Label(stats_inner, text=f"ATK: {char.atk}",
                        font=FONTS['normal'], fg=COLORS['error'], bg=COLORS['bg_dark']).grid(row=0, column=1, padx=10)
                tk.Label(stats_inner, text=f"DEF: {char.defense}",
                        font=FONTS['normal'], fg=COLORS['player_blue'], bg=COLORS['bg_dark']).grid(row=1, column=0, padx=10)
                tk.Label(stats_inner, text=f"SPD: {char.speed}",
                        font=FONTS['normal'], fg=COLORS['gold'], bg=COLORS['bg_dark']).grid(row=1, column=1, padx=10)
                
                tk.Label(card_frame, text=f"暴击: {int(char.crit_rate*100)}% / {int(char.crit_damage*100)}%",
                        font=FONTS['small'], fg=COLORS['text_dark'], bg=COLORS['bg_dark']).pack(pady=3)
                
                tk.Label(card_frame, text=f"技能: {char.skill_name}",
                        font=FONTS['small'], fg=COLORS['accent'], bg=COLORS['bg_dark']).pack(pady=2)
                tk.Label(card_frame, text=char.skill_effect,
                        font=FONTS['tiny'], fg=COLORS['text_dark'], bg=COLORS['bg_dark'], wraplength=200).pack(pady=3)
            
            for i in range(cols):
                scroll_frame.grid_columnconfigure(i, weight=1)


def main():
    root = tk.Tk()
    app = MainApp(root)
    root.mainloop()


if __name__ == "__main__":
    main()