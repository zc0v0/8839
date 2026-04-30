import copy
import random
from config import CHARACTERS, RARITY_CONFIG, RESET


class Character:
    def __init__(self, char_data):
        self.id = char_data['id']
        self.name = char_data['name']
        self.rarity = char_data['rarity']
        self.max_hp = char_data['hp']
        self.current_hp = char_data['hp']
        self.base_atk = char_data['atk']
        self.atk = char_data['atk']
        self.base_defense = char_data['defense']
        self.defense = char_data['defense']
        self.base_speed = char_data['speed']
        self.speed = char_data['speed']
        self.crit_rate = char_data['crit_rate']
        self.crit_damage = char_data['crit_damage']
        self.skill_name = char_data['skill_name']
        self.skill_damage = char_data['skill_damage']
        self.skill_effect = char_data['skill_effect']
        self.buffs = []
        self.debuffs = []

    def get_rarity_color(self):
        return RARITY_CONFIG.get(self.rarity, {}).get('color', RESET)

    def is_alive(self):
        return self.current_hp > 0

    def take_damage(self, damage):
        self.current_hp = max(0, self.current_hp - damage)
        return self.current_hp

    def heal(self, amount):
        healed = min(amount, self.max_hp - self.current_hp)
        self.current_hp += healed
        return healed

    def add_buff(self, buff_type, value, duration):
        self.buffs.append({
            'type': buff_type,
            'value': value,
            'duration': duration
        })
        if buff_type == 'defense':
            self.defense = int(self.base_defense * (1 + value))

    def add_debuff(self, debuff_type, value, duration):
        self.debuffs.append({
            'type': debuff_type,
            'value': value,
            'duration': duration
        })
        if debuff_type == 'speed':
            self.speed = int(self.base_speed * (1 - value))
        elif debuff_type == 'stun':
            self.stunned = True

    def process_turn_start(self):
        self.defense = self.base_defense
        self.speed = self.base_speed
        
        new_buffs = []
        for buff in self.buffs:
            buff['duration'] -= 1
            if buff['duration'] > 0:
                new_buffs.append(buff)
                if buff['type'] == 'defense':
                    self.defense = int(self.base_defense * (1 + buff['value']))
        self.buffs = new_buffs

        new_debuffs = []
        for debuff in self.debuffs:
            debuff['duration'] -= 1
            if debuff['duration'] > 0:
                new_debuffs.append(debuff)
                if debuff['type'] == 'speed':
                    self.speed = int(self.base_speed * (1 - debuff['value']))
        self.debuffs = new_debuffs

    def to_dict(self):
        return {
            'id': self.id,
            'name': self.name,
            'rarity': self.rarity,
            'hp': self.max_hp,
            'atk': self.base_atk,
            'defense': self.base_defense,
            'speed': self.base_speed,
            'crit_rate': self.crit_rate,
            'crit_damage': self.crit_damage,
            'skill_name': self.skill_name,
            'skill_damage': self.skill_damage,
            'skill_effect': self.skill_effect
        }

    @classmethod
    def from_dict(cls, data):
        return cls(data)

    def __str__(self):
        color = self.get_rarity_color()
        return f"{color}[{self.rarity}] {self.name}{RESET}"

    def display_info(self):
        color = self.get_rarity_color()
        lines = [
            f"{color}{'='*40}{RESET}",
            f"{color}{self.name}{RESET} [{self.rarity}]",
            f"{color}{'='*40}{RESET}",
            f" 生命值: {self.current_hp}/{self.max_hp}",
            f" 攻击力: {self.atk}",
            f" 防御力: {self.defense}",
            f" 速度: {self.speed}",
            f" 暴击率: {int(self.crit_rate * 100)}%",
            f" 暴击伤害: {int(self.crit_damage * 100)}%",
            f"{color}{'-'*40}{RESET}",
            f" 技能: {self.skill_name}",
            f" 效果: {self.skill_effect}",
            f"{color}{'='*40}{RESET}"
        ]
        return '\n'.join(lines)


class Enemy:
    def __init__(self, enemy_data, level=1):
        self.name = enemy_data['name']
        self.max_hp = int(enemy_data['hp'] * (1 + (level - 1) * 0.2))
        self.current_hp = self.max_hp
        self.atk = int(enemy_data['atk'] * (1 + (level - 1) * 0.15))
        self.defense = int(enemy_data['defense'] * (1 + (level - 1) * 0.1))
        self.speed = enemy_data['speed']
        self.crit_rate = enemy_data['crit_rate']
        self.crit_damage = enemy_data['crit_damage']
        self.buffs = []
        self.debuffs = []
        self.level = level

    def is_alive(self):
        return self.current_hp > 0

    def take_damage(self, damage):
        self.current_hp = max(0, self.current_hp - damage)
        return self.current_hp

    def process_turn_start(self):
        pass

    def __str__(self):
        return f"[Lv.{self.level}] {self.name}"
