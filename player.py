import json
import os
from character import Character
from config import INITIAL_GEMS, INITIAL_GOLD, MAX_TEAM_SIZE, RESET, YELLOW, GREEN, BOLD


SAVE_FILE = 'save_data.json'


class Player:
    def __init__(self):
        self.gems = INITIAL_GEMS
        self.gold = INITIAL_GOLD
        self.characters = []
        self.team = []
        self.wins = 0
        self.battles_fought = 0

    def add_character(self, character):
        self.characters.append(character)
        return True

    def remove_character(self, index):
        if 0 <= index < len(self.characters):
            removed = self.characters.pop(index)
            if removed in self.team:
                self.team.remove(removed)
            return True
        return False

    def get_characters_by_rarity(self, rarity):
        return [c for c in self.characters if c.rarity == rarity]

    def get_available_for_team(self):
        return [c for c in self.characters if c not in self.team]

    def add_to_team(self, character):
        if len(self.team) >= MAX_TEAM_SIZE:
            return False, f"队伍已满！最多 {MAX_TEAM_SIZE} 名角色"
        if character in self.team:
            return False, "该角色已在队伍中"
        self.team.append(character)
        return True, f"{character} 已加入队伍"

    def remove_from_team(self, index):
        if 0 <= index < len(self.team):
            removed = self.team.pop(index)
            return True, f"{removed} 已离开队伍"
        return False, "无效的队伍位置"

    def get_team_power(self):
        total_atk = sum(c.atk for c in self.team)
        total_def = sum(c.defense for c in self.team)
        total_speed = sum(c.speed for c in self.team)
        return int(total_atk + total_def + total_speed)

    def save(self):
        save_data = {
            'gems': self.gems,
            'gold': self.gold,
            'characters': [c.to_dict() for c in self.characters],
            'team_ids': [c.id for c in self.team],
            'wins': self.wins,
            'battles_fought': self.battles_fought
        }
        try:
            with open(SAVE_FILE, 'w', encoding='utf-8') as f:
                json.dump(save_data, f, ensure_ascii=False, indent=2)
            return True
        except Exception as e:
            print(f"保存失败: {e}")
            return False

    @classmethod
    def load(cls):
        if not os.path.exists(SAVE_FILE):
            return cls()
        
        try:
            with open(SAVE_FILE, 'r', encoding='utf-8') as f:
                save_data = json.load(f)
            
            player = cls()
            player.gems = save_data.get('gems', INITIAL_GEMS)
            player.gold = save_data.get('gold', INITIAL_GOLD)
            player.wins = save_data.get('wins', 0)
            player.battles_fought = save_data.get('battles_fought', 0)
            
            for char_dict in save_data.get('characters', []):
                player.characters.append(Character.from_dict(char_dict))
            
            team_ids = save_data.get('team_ids', [])
            for char in player.characters:
                if char.id in team_ids:
                    player.team.append(char)
                    if len(player.team) >= MAX_TEAM_SIZE:
                        break
            
            return player
        except Exception as e:
            print(f"加载存档失败，创建新存档: {e}")
            return cls()

    def display_resources(self):
        lines = [
            f"{BOLD}========== 资源信息 =========={RESET}",
            f" {GREEN}宝石: {self.gems}{RESET}",
            f" {YELLOW}金币: {self.gold}{RESET}",
            f" {BOLD}战斗记录: {self.wins}胜 / {self.battles_fought}战{RESET}",
            f"{BOLD}=============================={RESET}"
        ]
        return '\n'.join(lines)

    def display_team(self):
        if not self.team:
            return f"{YELLOW}当前队伍为空{RESET}"
        
        lines = [
            f"{BOLD}========== 出战队伍 =========={RESET}",
            f" 队伍战力: {self.get_team_power()}",
            f"{BOLD}------------------------------{RESET}"
        ]
        
        for i, char in enumerate(self.team):
            lines.append(f" [{i+1}] {char}")
            lines.append(f"     HP: {char.current_hp}/{char.max_hp} | ATK: {char.atk} | DEF: {char.defense} | SPD: {char.speed}")
        
        lines.append(f"{BOLD}=============================={RESET}")
        return '\n'.join(lines)

    def display_character_list(self, characters=None):
        if characters is None:
            characters = self.characters
        
        if not characters:
            return f"{YELLOW}没有角色{RESET}"
        
        lines = [f"{BOLD}========== 角色列表 ({len(characters)}个) =========={RESET}"]
        
        rarity_order = ['SSR', 'SR', 'R', 'N']
        sorted_chars = sorted(characters, key=lambda c: rarity_order.index(c.rarity))
        
        for i, char in enumerate(sorted_chars):
            lines.append(f" [{i+1}] {char}")
            lines.append(f"     HP: {char.current_hp}/{char.max_hp} | ATK: {char.atk} | DEF: {char.defense} | SPD: {char.speed}")
            lines.append(f"     技能: {char.skill_name}")
        
        lines.append(f"{BOLD}============================================={RESET}")
        return '\n'.join(lines)
