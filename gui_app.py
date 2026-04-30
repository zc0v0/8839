import tkinter as tk
from tkinter import ttk, messagebox
import threading
import time
import copy

from config import (
    SINGLE_PULL_COST, TEN_PULL_COST, MAX_TEAM_SIZE,
    RARITY_CONFIG, ENEMY_TEMPLATE, DIFFICULTY_NAMES
)
from player import Player
from gacha import GachaSystem
from battle import BattleSystem


RARITY_COLORS = {
    'SSR': '#FF69B4',
    'SR': '#40E0D0',
    'R': '#90EE90',
    'N': '#D3D3D3'
}

RARITY_BG_COLORS = {
    'SSR': '#4B0082',
    'SR': '#006666',
    'R': '#004400',
    'N': '#333333'
}


class GachaBattleApp:
    def __init__(self, root):
        self.root = root
        self.root.title("抽卡对战游戏")
        self.root.geometry("900x700")
        self.root.minsize(800, 600)
        
        self.player = Player.load()
        self.gacha = GachaSystem()
        
        self.current_frame = None
        self.create_menu_bar()
        self.show_main_menu()
        
        self.battle_running = False

    def create_menu_bar(self):
        menubar = tk.Menu(self.root)
        self.root.config(menu=menubar)
        
        game_menu = tk.Menu(menubar, tearoff=0)
        menubar.add_cascade(label="游戏", menu=game_menu)
        game_menu.add_command(label="保存游戏", command=self.save_game)
        game_menu.add_separator()
        game_menu.add_command(label="返回主菜单", command=self.show_main_menu)
        game_menu.add_separator()
        game_menu.add_command(label="退出", command=self.root.quit)
        
        help_menu = tk.Menu(menubar, tearoff=0)
        menubar.add_cascade(label="帮助", menu=help_menu)
        help_menu.add_command(label="关于", command=self.show_about)

    def save_game(self):
        if self.player.save():
            messagebox.showinfo("提示", "游戏已保存！")
        else:
            messagebox.showerror("错误", "保存失败！")

    def show_about(self):
        messagebox.showinfo("关于", "抽卡对战游戏 v1.0\n\n一款带保底机制的抽卡回合制战斗游戏")

    def clear_frame(self):
        if self.current_frame:
            self.current_frame.destroy()
        self.current_frame = tk.Frame(self.root)
        self.current_frame.pack(fill=tk.BOTH, expand=True, padx=10, pady=10)

    def show_main_menu(self):
        self.clear_frame()
        
        header = tk.Label(self.current_frame, text="🎮 抽卡对战游戏 🎮", font=("Arial", 24, "bold"))
        header.pack(pady=20)
        
        resource_frame = tk.LabelFrame(self.current_frame, text="资源信息", font=("Arial", 12, "bold"), padx=20, pady=10)
        resource_frame.pack(pady=10)
        
        tk.Label(resource_frame, text=f"💎 宝石: {self.player.gems}", font=("Arial", 12)).grid(row=0, column=0, padx=20)
        tk.Label(resource_frame, text=f"💰 金币: {self.player.gold}", font=("Arial", 12)).grid(row=0, column=1, padx=20)
        tk.Label(resource_frame, text=f"⚔️ 战绩: {self.player.wins}胜/{self.player.battles_fought}战", font=("Arial", 12)).grid(row=0, column=2, padx=20)
        
        team_frame = tk.LabelFrame(self.current_frame, text=f"当前队伍 ({len(self.player.team)}/{MAX_TEAM_SIZE})", font=("Arial", 12, "bold"), padx=20, pady=10)
        team_frame.pack(pady=10, fill=tk.X)
        
        if self.player.team:
            for i, char in enumerate(self.player.team):
                color = RARITY_COLORS.get(char.rarity, 'black')
                char_frame = tk.Frame(team_frame, relief=tk.GROOVE, bd=2, bg=RARITY_BG_COLORS.get(char.rarity, 'white'))
                char_frame.pack(side=tk.LEFT, padx=5, pady=5)
                
                tk.Label(char_frame, text=f"[{char.rarity}]", fg=color, font=("Arial", 10, "bold"), bg=RARITY_BG_COLORS.get(char.rarity, 'white')).pack()
                tk.Label(char_frame, text=char.name, fg='white', font=("Arial", 11, "bold"), bg=RARITY_BG_COLORS.get(char.rarity, 'white')).pack()
                tk.Label(char_frame, text=f"ATK:{char.atk} DEF:{char.defense} SPD:{char.speed}", fg='white', font=("Arial", 9), bg=RARITY_BG_COLORS.get(char.rarity, 'white')).pack()
        else:
            tk.Label(team_frame, text="队伍为空，请先组建队伍", fg='gray', font=("Arial", 11)).pack(pady=10)
        
        btn_frame = tk.Frame(self.current_frame)
        btn_frame.pack(pady=30)
        
        btn_style = {"font": ("Arial", 14, "bold"), "width": 15, "height": 2}
        
        tk.Button(btn_frame, text="🎰 抽卡", command=self.show_gacha_menu, **btn_style, bg='#FFD700').grid(row=0, column=0, padx=10, pady=10)
        tk.Button(btn_frame, text="👥 队伍", command=self.show_team_menu, **btn_style, bg='#87CEEB').grid(row=0, column=1, padx=10, pady=10)
        tk.Button(btn_frame, text="⚔️ 战斗", command=self.show_battle_menu, **btn_style, bg='#FF6B6B').grid(row=0, column=2, padx=10, pady=10)
        tk.Button(btn_frame, text="📚 收藏", command=self.show_collection, **btn_style, bg='#98FB98').grid(row=1, column=0, padx=10, pady=10)
        tk.Button(btn_frame, text="💾 保存", command=self.save_game, **btn_style, bg='#DDA0DD').grid(row=1, column=1, padx=10, pady=10)

    def show_gacha_menu(self):
        self.clear_frame()
        
        header = tk.Label(self.current_frame, text="🎰 抽卡系统 🎰", font=("Arial", 20, "bold"))
        header.pack(pady=15)
        
        resource_frame = tk.Frame(self.current_frame)
        resource_frame.pack(pady=5)
        tk.Label(resource_frame, text=f"💎 当前宝石: {self.player.gems}", font=("Arial", 12, "bold")).pack()
        
        pity_frame = tk.LabelFrame(self.current_frame, text="保底进度", font=("Arial", 11, "bold"), padx=10, pady=10)
        pity_frame.pack(pady=10)
        
        self.pity_labels = {}
        for rarity in ['SSR', 'SR']:
            config = RARITY_CONFIG[rarity]
            counter = self.gacha.pity_counters[rarity]
            remaining = config['hard_pity'] - counter if config['hard_pity'] > 0 else 0
            actual_rate = self.gacha.get_actual_rate(rarity) * 100
            
            frame = tk.Frame(pity_frame)
            frame.pack(side=tk.LEFT, padx=20)
            tk.Label(frame, text=f"{rarity}", font=("Arial", 12, "bold"), fg=RARITY_COLORS[rarity]).pack()
            lbl = tk.Label(frame, text=f"已抽{counter}次 | 概率{actual_rate:.0f}% | 保底剩余{remaining}次", font=("Arial", 10))
            lbl.pack()
            self.pity_labels[rarity] = lbl
        
        self.result_text = tk.Text(self.current_frame, height=15, width=80, font=("Arial", 10))
        self.result_text.pack(pady=10)
        
        btn_frame = tk.Frame(self.current_frame)
        btn_frame.pack(pady=15)
        
        tk.Button(btn_frame, text=f"单抽 ({SINGLE_PULL_COST}💎)", command=lambda: self.do_single_pull(), 
                  font=("Arial", 14, "bold"), width=18, height=2, bg='#FFD700').pack(side=tk.LEFT, padx=10)
        tk.Button(btn_frame, text=f"十连抽 ({TEN_PULL_COST}💎)\n保底SR以上", command=lambda: self.do_ten_pull(), 
                  font=("Arial", 14, "bold"), width=18, height=2, bg='#FF69B4').pack(side=tk.LEFT, padx=10)
        
        tk.Button(self.current_frame, text="← 返回主菜单", command=self.show_main_menu, font=("Arial", 12)).pack(pady=10)

    def update_pity_display(self):
        for rarity in ['SSR', 'SR']:
            config = RARITY_CONFIG[rarity]
            counter = self.gacha.pity_counters[rarity]
            remaining = config['hard_pity'] - counter if config['hard_pity'] > 0 else 0
            actual_rate = self.gacha.get_actual_rate(rarity) * 100
            
            if rarity in self.pity_labels:
                self.pity_labels[rarity].config(
                    text=f"已抽{counter}次 | 概率{actual_rate:.0f}% | 保底剩余{remaining}次"
                )

    def display_character_result(self, character, is_ten_pull=False, idx=0):
        color = RARITY_COLORS.get(character.rarity, 'black')
        
        if is_ten_pull:
            prefix = f"[{idx+1}] "
        else:
            prefix = ""
        
        self.result_text.insert(tk.END, f"\n{prefix}", 'normal')
        self.result_text.insert(tk.END, f"[{character.rarity}] ", f'rarity_{character.rarity}')
        self.result_text.insert(tk.END, f"{character.name}\n", f'name_{character.rarity}')
        self.result_text.insert(tk.END, f"    HP:{character.max_hp} ATK:{character.atk} DEF:{character.defense} SPD:{character.speed}\n", 'normal')
        self.result_text.insert(tk.END, f"    技能: {character.skill_name} - {character.skill_effect}\n", 'skill')
        
        self.result_text.tag_config(f'rarity_{character.rarity}', foreground=color, font=("Arial", 11, "bold"))
        self.result_text.tag_config(f'name_{character.rarity}', foreground=color, font=("Arial", 13, "bold"))
        self.result_text.tag_config('skill', foreground='#888888', font=("Arial", 9))
        
        self.result_text.see(tk.END)

    def do_single_pull(self):
        if self.player.gems < SINGLE_PULL_COST:
            messagebox.showerror("错误", f"宝石不足！需要 {SINGLE_PULL_COST} 宝石")
            return
        
        self.result_text.delete(1.0, tk.END)
        self.result_text.insert(tk.END, "🎲 正在抽取...\n", 'normal')
        self.root.update()
        time.sleep(0.3)
        
        result, info = self.gacha.single_pull(self.player)
        self.player.save()
        
        self.result_text.delete(1.0, tk.END)
        self.result_text.insert(tk.END, "✨ 抽卡结果 ✨\n\n", 'header')
        self.result_text.tag_config('header', font=("Arial", 12, "bold"))
        
        self.display_character_result(result)
        
        self.result_text.insert(tk.END, f"\n{'='*50}\n", 'sep')
        self.result_text.insert(tk.END, f"{info}\n", 'info')
        self.result_text.tag_config('sep', foreground='#888888')
        self.result_text.tag_config('info', foreground='#666666')
        
        self.update_pity_display()
        self.show_main_menu()
        self.show_gacha_menu()

    def do_ten_pull(self):
        if self.player.gems < TEN_PULL_COST:
            messagebox.showerror("错误", f"宝石不足！需要 {TEN_PULL_COST} 宝石")
            return
        
        self.result_text.delete(1.0, tk.END)
        self.result_text.insert(tk.END, "🎲 十连抽进行中...\n", 'normal')
        self.root.update()
        
        results, info = self.gacha.ten_pull(self.player)
        self.player.save()
        
        self.result_text.delete(1.0, tk.END)
        self.result_text.insert(tk.END, "✨✨ 十连抽结果 ✨✨\n\n", 'header')
        self.result_text.tag_config('header', font=("Arial", 14, "bold"))
        
        for i, char in enumerate(results):
            self.display_character_result(char, is_ten_pull=True, idx=i)
            self.root.update()
            time.sleep(0.15)
        
        ssr_count = sum(1 for c in results if c.rarity == 'SSR')
        sr_count = sum(1 for c in results if c.rarity == 'SR')
        self.result_text.insert(tk.END, f"\n{'='*50}\n", 'sep')
        self.result_text.insert(tk.END, f"SSR: {ssr_count}个 | SR: {sr_count}个\n", 'summary')
        self.result_text.insert(tk.END, f"{info}\n", 'info')
        self.result_text.tag_config('summary', font=("Arial", 11, "bold"))
        
        self.update_pity_display()

    def show_team_menu(self):
        self.clear_frame()
        
        header = tk.Label(self.current_frame, text="👥 队伍管理 👥", font=("Arial", 20, "bold"))
        header.pack(pady=15)
        
        team_frame = tk.LabelFrame(self.current_frame, text=f"当前出战队伍 ({len(self.player.team)}/{MAX_TEAM_SIZE})", font=("Arial", 12, "bold"), padx=10, pady=10)
        team_frame.pack(pady=10, fill=tk.X)
        
        self.team_listbox = tk.Listbox(team_frame, height=4, font=("Arial", 12), selectmode=tk.SINGLE)
        self.team_listbox.pack(side=tk.LEFT, fill=tk.BOTH, expand=True, padx=5)
        
        scrollbar = tk.Scrollbar(team_frame, orient=tk.VERTICAL, command=self.team_listbox.yview)
        scrollbar.pack(side=tk.RIGHT, fill=tk.Y)
        self.team_listbox.config(yscrollcommand=scrollbar.set)
        
        self.refresh_team_list()
        
        btn_frame1 = tk.Frame(self.current_frame)
        btn_frame1.pack(pady=10)
        
        tk.Button(btn_frame1, text="移除选中角色", command=self.remove_from_team, font=("Arial", 11), width=15).pack(side=tk.LEFT, padx=5)
        
        available_frame = tk.LabelFrame(self.current_frame, text="可添加角色", font=("Arial", 12, "bold"), padx=10, pady=10)
        available_frame.pack(pady=10, fill=tk.BOTH, expand=True)
        
        self.available_listbox = tk.Listbox(available_frame, height=8, font=("Arial", 11), selectmode=tk.SINGLE)
        self.available_listbox.pack(side=tk.LEFT, fill=tk.BOTH, expand=True, padx=5)
        
        scrollbar2 = tk.Scrollbar(available_frame, orient=tk.VERTICAL, command=self.available_listbox.yview)
        scrollbar2.pack(side=tk.RIGHT, fill=tk.Y)
        self.available_listbox.config(yscrollcommand=scrollbar2.set)
        
        self.refresh_available_list()
        
        btn_frame2 = tk.Frame(self.current_frame)
        btn_frame2.pack(pady=10)
        
        tk.Button(btn_frame2, text="添加选中角色", command=self.add_to_team, font=("Arial", 11), width=15).pack(side=tk.LEFT, padx=5)
        tk.Button(btn_frame2, text="查看角色详情", command=self.show_character_detail, font=("Arial", 11), width=15).pack(side=tk.LEFT, padx=5)
        
        tk.Button(self.current_frame, text="← 返回主菜单", command=self.show_main_menu, font=("Arial", 12)).pack(pady=10)

    def refresh_team_list(self):
        self.team_listbox.delete(0, tk.END)
        if not self.player.team:
            self.team_listbox.insert(tk.END, "  (队伍为空)")
        else:
            for i, char in enumerate(self.player.team):
                self.team_listbox.insert(tk.END, f"  [{char.rarity}] {char.name} - ATK:{char.atk} DEF:{char.defense} SPD:{char.speed}")

    def refresh_available_list(self):
        self.available_listbox.delete(0, tk.END)
        available = self.player.get_available_for_team()
        
        rarity_order = ['SSR', 'SR', 'R', 'N']
        sorted_available = sorted(available, key=lambda c: rarity_order.index(c.rarity))
        
        if not sorted_available:
            self.available_listbox.insert(tk.END, "  (无可添加角色)")
        else:
            for char in sorted_available:
                self.available_listbox.insert(tk.END, f"  [{char.rarity}] {char.name} - ATK:{char.atk} DEF:{char.defense} SPD:{char.speed}")

    def add_to_team(self):
        if len(self.player.team) >= MAX_TEAM_SIZE:
            messagebox.showwarning("提示", f"队伍已满！最多 {MAX_TEAM_SIZE} 名角色")
            return
        
        available = self.player.get_available_for_team()
        if not available:
            messagebox.showwarning("提示", "没有可添加的角色")
            return
        
        selection = self.available_listbox.curselection()
        if not selection:
            messagebox.showwarning("提示", "请先选择一个角色")
            return
        
        idx = selection[0]
        rarity_order = ['SSR', 'SR', 'R', 'N']
        sorted_available = sorted(available, key=lambda c: rarity_order.index(c.rarity))
        
        if 0 <= idx < len(sorted_available):
            success, msg = self.player.add_to_team(sorted_available[idx])
            if success:
                self.player.save()
                self.refresh_team_list()
                self.refresh_available_list()
                messagebox.showinfo("成功", msg)
            else:
                messagebox.showerror("错误", msg)

    def remove_from_team(self):
        if not self.player.team:
            messagebox.showwarning("提示", "队伍为空")
            return
        
        selection = self.team_listbox.curselection()
        if not selection:
            messagebox.showwarning("提示", "请先选择一个角色")
            return
        
        idx = selection[0]
        success, msg = self.player.remove_from_team(idx)
        if success:
            self.player.save()
            self.refresh_team_list()
            self.refresh_available_list()
            messagebox.showinfo("成功", msg)
        else:
            messagebox.showerror("错误", msg)

    def show_character_detail(self):
        selection = self.available_listbox.curselection()
        if not selection:
            messagebox.showwarning("提示", "请先选择一个角色")
            return
        
        available = self.player.get_available_for_team()
        rarity_order = ['SSR', 'SR', 'R', 'N']
        sorted_available = sorted(available, key=lambda c: rarity_order.index(c.rarity))
        
        idx = selection[0]
        if 0 <= idx < len(sorted_available):
            char = sorted_available[idx]
            detail_window = tk.Toplevel(self.root)
            detail_window.title(f"角色详情 - {char.name}")
            detail_window.geometry("400x350")
            detail_window.resizable(False, False)
            
            header = tk.Label(detail_window, text=f"[{char.rarity}] {char.name}", font=("Arial", 16, "bold"), fg=RARITY_COLORS.get(char.rarity, 'black'))
            header.pack(pady=10)
            
            info_frame = tk.LabelFrame(detail_window, text="基础属性", font=("Arial", 11, "bold"), padx=20, pady=10)
            info_frame.pack(pady=10, fill=tk.X, padx=20)
            
            tk.Label(info_frame, text=f"生命值: {char.max_hp}", font=("Arial", 11)).grid(row=0, column=0, sticky=tk.W, pady=3)
            tk.Label(info_frame, text=f"攻击力: {char.atk}", font=("Arial", 11)).grid(row=0, column=1, sticky=tk.W, padx=20, pady=3)
            tk.Label(info_frame, text=f"防御力: {char.defense}", font=("Arial", 11)).grid(row=1, column=0, sticky=tk.W, pady=3)
            tk.Label(info_frame, text=f"速度: {char.speed}", font=("Arial", 11)).grid(row=1, column=1, sticky=tk.W, padx=20, pady=3)
            tk.Label(info_frame, text=f"暴击率: {int(char.crit_rate*100)}%", font=("Arial", 11)).grid(row=2, column=0, sticky=tk.W, pady=3)
            tk.Label(info_frame, text=f"暴击伤害: {int(char.crit_damage*100)}%", font=("Arial", 11)).grid(row=2, column=1, sticky=tk.W, padx=20, pady=3)
            
            skill_frame = tk.LabelFrame(detail_window, text=f"技能: {char.skill_name}", font=("Arial", 11, "bold"), padx=20, pady=10)
            skill_frame.pack(pady=10, fill=tk.X, padx=20)
            
            tk.Label(skill_frame, text=char.skill_effect, font=("Arial", 10), wraplength=340).pack()
            
            tk.Button(detail_window, text="关闭", command=detail_window.destroy, font=("Arial", 11), width=10).pack(pady=10)

    def show_collection(self):
        self.clear_frame()
        
        header = tk.Label(self.current_frame, text="📚 角色收藏 📚", font=("Arial", 20, "bold"))
        header.pack(pady=15)
        
        total = len(self.player.characters)
        ssr = len(self.player.get_characters_by_rarity('SSR'))
        sr = len(self.player.get_characters_by_rarity('SR'))
        r = len(self.player.get_characters_by_rarity('R'))
        n = len(self.player.get_characters_by_rarity('N'))
        
        stats_frame = tk.Frame(self.current_frame)
        stats_frame.pack(pady=5)
        tk.Label(stats_frame, text=f"总计: {total} 个角色 | SSR:{ssr} SR:{sr} R:{r} N:{n}", font=("Arial", 12, "bold")).pack()
        
        if not self.player.characters:
            tk.Label(self.current_frame, text="还没有角色，快去抽卡吧！", fg='gray', font=("Arial", 14)).pack(pady=50)
        else:
            container = tk.Frame(self.current_frame)
            container.pack(fill=tk.BOTH, expand=True, pady=10)
            
            canvas = tk.Canvas(container)
            scrollbar = tk.Scrollbar(container, orient="vertical", command=canvas.yview)
            scrollable_frame = tk.Frame(canvas)
            
            scrollable_frame.bind(
                "<Configure>",
                lambda e: canvas.configure(scrollregion=canvas.bbox("all"))
            )
            
            canvas.create_window((0, 0), window=scrollable_frame, anchor="nw")
            canvas.configure(yscrollcommand=scrollbar.set)
            
            rarity_order = ['SSR', 'SR', 'R', 'N']
            sorted_chars = sorted(self.player.characters, key=lambda c: rarity_order.index(c.rarity))
            
            row, col = 0, 0
            max_cols = 4
            
            for char in sorted_chars:
                char_frame = tk.LabelFrame(
                    scrollable_frame, 
                    text=f"[{char.rarity}]", 
                    font=("Arial", 10, "bold"),
                    fg=RARITY_COLORS.get(char.rarity, 'black'),
                    bg=RARITY_BG_COLORS.get(char.rarity, 'white'),
                    padx=10, pady=5
                )
                char_frame.grid(row=row, column=col, padx=10, pady=10, sticky=tk.NSEW)
                
                tk.Label(char_frame, text=char.name, font=("Arial", 12, "bold"), fg='white', bg=RARITY_BG_COLORS.get(char.rarity, 'white')).pack()
                tk.Label(char_frame, text=f"HP:{char.max_hp} ATK:{char.atk}", font=("Arial", 10), fg='white', bg=RARITY_BG_COLORS.get(char.rarity, 'white')).pack()
                tk.Label(char_frame, text=f"DEF:{char.defense} SPD:{char.speed}", font=("Arial", 10), fg='white', bg=RARITY_BG_COLORS.get(char.rarity, 'white')).pack()
                tk.Label(char_frame, text=f"技能: {char.skill_name}", font=("Arial", 9), fg='#DDDDDD', bg=RARITY_BG_COLORS.get(char.rarity, 'white')).pack()
                
                col += 1
                if col >= max_cols:
                    col = 0
                    row += 1
            
            canvas.pack(side="left", fill="both", expand=True)
            scrollbar.pack(side="right", fill="y")
        
        tk.Button(self.current_frame, text="← 返回主菜单", command=self.show_main_menu, font=("Arial", 12)).pack(pady=10)

    def show_battle_menu(self):
        if not self.player.team:
            messagebox.showwarning("提示", "请先组建队伍！")
            return
        
        self.clear_frame()
        
        header = tk.Label(self.current_frame, text="⚔️ 选择战斗难度 ⚔️", font=("Arial", 20, "bold"))
        header.pack(pady=20)
        
        team_power = self.player.get_team_power()
        tk.Label(self.current_frame, text=f"当前队伍战力: {team_power}", font=("Arial", 14, "bold")).pack(pady=10)
        
        team_frame = tk.LabelFrame(self.current_frame, text="出战队伍", font=("Arial", 12, "bold"), padx=10, pady=10)
        team_frame.pack(pady=10)
        
        for char in self.player.team:
            tk.Label(team_frame, text=f"[{char.rarity}] {char.name} - ATK:{char.atk} DEF:{char.defense} SPD:{char.speed}", 
                     font=("Arial", 11), fg=RARITY_COLORS.get(char.rarity, 'black')).pack()
        
        btn_frame = tk.Frame(self.current_frame)
        btn_frame.pack(pady=30)
        
        difficulties = [
            ('简单', 'easy', 1, '推荐战力 100+'),
            ('普通', 'normal', 1, '推荐战力 150+'),
            ('困难', 'hard', 1, '推荐战力 200+'),
            ('BOSS', 'boss', 2, '推荐战力 300+')
        ]
        
        for name, key, level, recommend in difficulties:
            btn = tk.Button(btn_frame, text=f"{name}\n{recommend}", 
                          command=lambda k=key, l=level: self.start_battle(k, l),
                          font=("Arial", 12, "bold"), width=18, height=3)
            btn.pack(side=tk.LEFT, padx=10)
        
        tk.Button(self.current_frame, text="← 返回主菜单", command=self.show_main_menu, font=("Arial", 12)).pack(pady=10)

    def start_battle(self, difficulty, level):
        self.clear_frame()
        self.battle_running = True
        
        header = tk.Label(self.current_frame, text=f"⚔️ 战斗中 - {DIFFICULTY_NAMES[difficulty]} ⚔️", font=("Arial", 18, "bold"))
        header.pack(pady=10)
        
        status_frame = tk.Frame(self.current_frame)
        status_frame.pack(fill=tk.X, pady=10)
        
        left_frame = tk.LabelFrame(status_frame, text="我方队伍", font=("Arial", 12, "bold"), fg='blue', padx=10, pady=10)
        left_frame.pack(side=tk.LEFT, fill=tk.BOTH, expand=True, padx=5)
        
        right_frame = tk.LabelFrame(status_frame, text="敌方队伍", font=("Arial", 12, "bold"), fg='red', padx=10, pady=10)
        right_frame.pack(side=tk.RIGHT, fill=tk.BOTH, expand=True, padx=5)
        
        self.player_status_labels = {}
        self.enemy_status_labels = {}
        
        for i, char in enumerate(self.player.team):
            char_copy = copy.deepcopy(char)
            char_copy.current_hp = char_copy.max_hp
            frame = tk.Frame(left_frame)
            frame.pack(fill=tk.X, pady=3)
            
            name_lbl = tk.Label(frame, text=f"[{char.rarity}] {char.name}", font=("Arial", 11, "bold"), fg=RARITY_COLORS.get(char.rarity, 'black'))
            name_lbl.pack(anchor=tk.W)
            
            hp_frame = tk.Frame(frame)
            hp_frame.pack(fill=tk.X)
            
            hp_lbl = tk.Label(hp_frame, text=f"HP: {char.current_hp}/{char.max_hp}", font=("Arial", 10))
            hp_lbl.pack(side=tk.LEFT)
            
            self.player_status_labels[i] = {
                'char': char_copy,
                'hp_label': hp_lbl
            }
        
        enemy_template = ENEMY_TEMPLATE[difficulty]
        enemies = []
        for template in enemy_template:
            if len(enemies) < len(self.player.team) + 1:
                from character import Enemy
                enemies.append(Enemy(template, level))
        
        for i, enemy in enumerate(enemies):
            frame = tk.Frame(right_frame)
            frame.pack(fill=tk.X, pady=3)
            
            name_lbl = tk.Label(frame, text=f"[Lv.{level}] {enemy.name}", font=("Arial", 11, "bold"), fg='red')
            name_lbl.pack(anchor=tk.W)
            
            hp_frame = tk.Frame(frame)
            hp_frame.pack(fill=tk.X)
            
            hp_lbl = tk.Label(hp_frame, text=f"HP: {enemy.current_hp}/{enemy.max_hp}", font=("Arial", 10))
            hp_lbl.pack(side=tk.LEFT)
            
            self.enemy_status_labels[i] = {
                'enemy': enemy,
                'hp_label': hp_lbl
            }
        
        log_frame = tk.LabelFrame(self.current_frame, text="战斗日志", font=("Arial", 12, "bold"), padx=10, pady=10)
        log_frame.pack(fill=tk.BOTH, expand=True, pady=10)
        
        self.battle_log_text = tk.Text(log_frame, height=15, font=("Arial", 10))
        self.battle_log_text.pack(fill=tk.BOTH, expand=True)
        
        self.battle_control_frame = tk.Frame(self.current_frame)
        self.battle_control_frame.pack(pady=10)
        
        self.battle_result_label = tk.Label(self.current_frame, text="", font=("Arial", 16, "bold"))
        self.battle_result_label.pack(pady=5)
        
        self.battle_thread = threading.Thread(target=self.run_battle_thread, args=(difficulty, level))
        self.battle_thread.daemon = True
        self.battle_thread.start()

    def run_battle_thread(self, difficulty, level):
        battle = BattleSystem()
        
        player_team_copy = [copy.deepcopy(c) for c in self.player.team]
        for c in player_team_copy:
            c.current_hp = c.max_hp
        
        battle.player_team = player_team_copy
        battle.battle_log = []
        battle.is_skill_turn = {}
        battle.turn = 0
        for char in player_team_copy:
            battle.is_skill_turn[char.id] = True
        
        enemy_template = ENEMY_TEMPLATE[difficulty]
        battle.enemy_team = []
        from character import Enemy
        for template in enemy_template:
            if len(battle.enemy_team) < len(self.player.team) + 1:
                battle.enemy_team.append(Enemy(template, level))
        
        self.add_battle_log(f"\n{'='*60}")
        self.add_battle_log(f"               ⚔️  战斗开始  ⚔️")
        self.add_battle_log(f"            难度: {DIFFICULTY_NAMES[difficulty]}  Lv.{level}")
        self.add_battle_log(f"{'='*60}\n")
        time.sleep(1)
        
        result = None
        while result is None and self.battle_running:
            battle.turn += 1
            
            self.add_battle_log(f"\n{'='*60}")
            self.add_battle_log(f"                   第 {battle.turn} 回合")
            self.add_battle_log(f"{'='*60}")
            
            self.add_battle_log("\n【我方队伍】")
            for char in battle.player_team:
                status = "存活" if char.is_alive() else "阵亡"
                self.add_battle_log(f"  {char.name} | HP: {char.current_hp}/{char.max_hp} | {status}")
            
            self.add_battle_log("\n【敌方队伍】")
            for enemy in battle.enemy_team:
                status = "存活" if enemy.is_alive() else "阵亡"
                self.add_battle_log(f"  {enemy.name} | HP: {enemy.current_hp}/{enemy.max_hp} | {status}")
            
            self.add_battle_log(f"\n{'-'*60}")
            time.sleep(0.8)
            
            action_order = battle.get_action_order()
            
            for unit, unit_type in action_order:
                if not self.battle_running:
                    break
                
                if unit_type == 'player':
                    self.player_action_gui(battle, unit)
                else:
                    self.enemy_action_gui(battle, unit)
                
                time.sleep(0.6)
                
                result = battle.check_battle_end()
                if result:
                    break
            
            self.update_status_display(battle)
        
        if result:
            self.end_battle_gui(result, battle)

    def add_battle_log(self, message):
        self.root.after(0, lambda: self._insert_log(message))

    def _insert_log(self, message):
        self.battle_log_text.insert(tk.END, message + "\n")
        self.battle_log_text.see(tk.END)

    def update_status_display(self, battle):
        self.root.after(0, lambda: self._do_update_status(battle))

    def _do_update_status(self, battle):
        for i, char in enumerate(battle.player_team):
            if i in self.player_status_labels:
                self.player_status_labels[i]['hp_label'].config(
                    text=f"HP: {char.current_hp}/{char.max_hp}"
                )
        
        for i, enemy in enumerate(battle.enemy_team):
            if i in self.enemy_status_labels:
                self.enemy_status_labels[i]['hp_label'].config(
                    text=f"HP: {enemy.current_hp}/{enemy.max_hp}"
                )

    def player_action_gui(self, battle, character):
        character.process_turn_start()
        
        if not character.is_alive():
            return
        
        is_stunned = any(d['type'] == 'stun' for d in character.debuffs)
        if is_stunned:
            self.add_battle_log(f"  {character.name} 处于眩晕状态，无法行动")
            return
        
        alive_enemies = [e for e in battle.enemy_team if e.is_alive()]
        if not alive_enemies:
            return
        
        target = alive_enemies[0]
        
        if battle.is_skill_turn.get(character.id, True):
            self.execute_skill_gui(battle, character, target, 'player')
            battle.is_skill_turn[character.id] = False
        else:
            self.execute_attack_gui(battle, character, target, 'player')
            battle.is_skill_turn[character.id] = True

    def enemy_action_gui(self, battle, enemy):
        if not enemy.is_alive():
            return
        
        alive_players = [c for c in battle.player_team if c.is_alive()]
        if not alive_players:
            return
        
        target = alive_players[0]
        
        import random
        if random.random() < 0.3:
            self.execute_skill_gui(battle, enemy, target, 'enemy')
        else:
            self.execute_attack_gui(battle, enemy, target, 'enemy')

    def execute_attack_gui(self, battle, attacker, defender, unit_type):
        import random
        
        base_damage = attacker.atk * 1.0
        is_crit = random.random() < attacker.crit_rate
        if is_crit:
            base_damage *= attacker.crit_damage
        
        defense = defender.defense
        reduction = defense / (defense + 100)
        damage = max(1, int(base_damage * (1 - reduction)))
        
        defender.take_damage(damage)
        
        crit_text = " [暴击!]" if is_crit else ""
        attacker_name = attacker.name
        defender_name = defender.name
        
        if unit_type == 'player':
            self.add_battle_log(f"  🔵 {attacker_name} 攻击 🔴 {defender_name}，造成 {damage} 点伤害{crit_text}")
        else:
            self.add_battle_log(f"  🔴 {attacker_name} 攻击 🔵 {defender_name}，造成 {damage} 点伤害{crit_text}")
        
        if not defender.is_alive():
            self.add_battle_log(f"  ✦ {defender_name} 被击败了！")

    def execute_skill_gui(self, battle, attacker, defender, unit_type):
        import random
        
        if unit_type == 'player':
            skill_mult = attacker.skill_damage
            skill_name = attacker.skill_name
        else:
            skill_mult = 1.5
            skill_name = "重击"
        
        base_damage = attacker.atk * skill_mult
        is_crit = random.random() < attacker.crit_rate
        if is_crit:
            base_damage *= attacker.crit_damage
        
        defense = defender.defense
        reduction = defense / (defense + 100)
        damage = max(1, int(base_damage * (1 - reduction)))
        
        defender.take_damage(damage)
        
        crit_text = " [暴击!]" if is_crit else ""
        attacker_name = attacker.name
        defender_name = defender.name
        
        if unit_type == 'player':
            self.add_battle_log(f"  🔵 {attacker_name} 使用 【{skill_name}】 对 🔴 {defender_name} 造成 {damage} 点伤害{crit_text}")
            
            if '眩晕' in attacker.skill_effect:
                if random.random() < 0.5:
                    defender.add_debuff('stun', 1.0, 1)
                    self.add_battle_log(f"  ✦ {defender_name} 被眩晕了！")
            
            if '降低目标速度' in attacker.skill_effect:
                if '50%' in attacker.skill_effect:
                    defender.add_debuff('speed', 0.5, 2)
                    self.add_battle_log(f"  ✦ {defender_name} 速度降低50%，持续2回合！")
                else:
                    defender.add_debuff('speed', 0.3, 1)
                    self.add_battle_log(f"  ✦ {defender_name} 速度降低30%，持续1回合！")
            
            if '防御提升' in attacker.skill_effect:
                attacker.add_buff('defense', 0.5, 1)
                self.add_battle_log(f"  ✦ {attacker_name} 防御提升50%，持续1回合！")
        else:
            self.add_battle_log(f"  🔴 {attacker_name} 使用 【{skill_name}】 对 🔵 {defender_name} 造成 {damage} 点伤害{crit_text}")
        
        if not defender.is_alive():
            self.add_battle_log(f"  ✦ {defender_name} 被击败了！")

    def end_battle_gui(self, result, battle):
        self.root.after(0, lambda: self._show_battle_result(result))

    def _show_battle_result(self, result):
        if result == 'player_win':
            self.battle_result_label.config(text="🎉 胜利！🎉", fg='green')
            gems_reward = 200
            gold_reward = 500
            self.player.wins += 1
        else:
            self.battle_result_label.config(text="💀 战败... 💀", fg='red')
            gems_reward = 50
            gold_reward = 100
        
        self.player.gems += gems_reward
        self.player.gold += gold_reward
        self.player.battles_fought += 1
        self.player.save()
        
        self.add_battle_log(f"\n{'='*60}")
        if result == 'player_win':
            self.add_battle_log(f"               🎉  胜利！🎉")
        else:
            self.add_battle_log(f"               💀  战败... 💀")
        self.add_battle_log(f"               获得 {gems_reward} 宝石")
        self.add_battle_log(f"               获得 {gold_reward} 金币")
        self.add_battle_log(f"{'='*60}\n")
        
        for widget in self.battle_control_frame.winfo_children():
            widget.destroy()
        
        tk.Button(self.battle_control_frame, text="返回主菜单", command=self.show_main_menu, font=("Arial", 12, "bold"), width=15).pack(pady=5)


def main():
    root = tk.Tk()
    
    try:
        root.tk.call('tk', 'scaling', 1.0)
    except:
        pass
    
    app = GachaBattleApp(root)
    root.mainloop()


if __name__ == "__main__":
    main()
