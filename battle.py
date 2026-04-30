import random
import copy
from character import Character, Enemy
from config import (
    ENEMY_TEMPLATE, DIFFICULTY_NAMES,
    RESET, BOLD, RED, GREEN, YELLOW, BLUE
)


class BattleSystem:
    def __init__(self):
        self.turn = 0
        self.battle_log = []
        self.player_team = []
        self.enemy_team = []
        self.is_skill_turn = {}

    def add_log(self, message):
        self.battle_log.append(message)
        print(message)

    def calculate_damage(self, attacker, defender, base_damage_multiplier=1.0):
        base_damage = attacker.atk * base_damage_multiplier
        
        is_crit = random.random() < attacker.crit_rate
        if is_crit:
            crit_mult = attacker.crit_damage
            base_damage *= crit_mult
        else:
            crit_mult = 1.0
        
        defense = defender.defense
        reduction = defense / (defense + 100)
        final_damage = max(1, int(base_damage * (1 - reduction)))
        
        return final_damage, is_crit, crit_mult

    def get_action_order(self):
        all_units = [(char, 'player') for char in self.player_team if char.is_alive()]
        all_units += [(enemy, 'enemy') for enemy in self.enemy_team if enemy.is_alive()]
        
        all_units.sort(key=lambda x: x[0].speed, reverse=True)
        return all_units

    def execute_attack(self, attacker, defender, unit_type):
        damage, is_crit, crit_mult = self.calculate_damage(attacker, defender, 1.0)
        defender.take_damage(damage)
        
        if unit_type == 'player':
            attacker_color = GREEN
            defender_color = RED
        else:
            attacker_color = RED
            defender_color = GREEN
        
        crit_text = f" {YELLOW}[暴击!]{RESET}" if is_crit else ""
        self.add_log(
            f"  {attacker_color}{attacker.name}{RESET} 攻击 "
            f"{defender_color}{defender.name}{RESET}，造成 {RED}{damage}{RESET} 点伤害{crit_text}"
        )
        
        if not defender.is_alive():
            self.add_log(f"  {YELLOW}✦ {defender.name} 被击败了！{RESET}")
        
        return damage

    def execute_skill(self, attacker, defender, unit_type):
        if unit_type == 'player':
            skill_mult = attacker.skill_damage
            skill_name = attacker.skill_name
            attacker_color = GREEN
            defender_color = RED
        else:
            skill_mult = 1.5
            skill_name = "重击"
            attacker_color = RED
            defender_color = GREEN
        
        damage, is_crit, crit_mult = self.calculate_damage(attacker, defender, skill_mult)
        defender.take_damage(damage)
        
        crit_text = f" {YELLOW}[暴击!]{RESET}" if is_crit else ""
        self.add_log(
            f"  {attacker_color}{attacker.name}{RESET} 使用 {BLUE}【{skill_name}】{RESET}"
            f" 对 {defender_color}{defender.name}{RESET} 造成 {RED}{damage}{RESET} 点伤害{crit_text}"
        )
        
        if unit_type == 'player':
            if '眩晕' in attacker.skill_effect or '眩晕' in attacker.skill_effect:
                if random.random() < 0.5:
                    defender.add_debuff('stun', 1.0, 1)
                    self.add_log(f"  {YELLOW}✦ {defender.name} 被眩晕了！{RESET}")
            
            if '降低目标速度' in attacker.skill_effect:
                if '50%' in attacker.skill_effect:
                    defender.add_debuff('speed', 0.5, 2)
                    self.add_log(f"  {YELLOW}✦ {defender.name} 速度降低50%，持续2回合！{RESET}")
                else:
                    defender.add_debuff('speed', 0.3, 1)
                    self.add_log(f"  {YELLOW}✦ {defender.name} 速度降低30%，持续1回合！{RESET}")
            
            if '防御提升' in attacker.skill_effect:
                attacker.add_buff('defense', 0.5, 1)
                self.add_log(f"  {YELLOW}✦ {attacker.name} 防御提升50%，持续1回合！{RESET}")
        
        if not defender.is_alive():
            self.add_log(f"  {YELLOW}✦ {defender.name} 被击败了！{RESET}")
        
        return damage

    def player_action(self, character, action_order):
        character.process_turn_start()
        
        if not character.is_alive():
            return
        
        is_stunned = any(d['type'] == 'stun' for d in character.debuffs)
        if is_stunned:
            self.add_log(f"  {GREEN}{character.name}{RESET} {YELLOW}处于眩晕状态，无法行动{RESET}")
            return
        
        alive_enemies = [e for e in self.enemy_team if e.is_alive()]
        if not alive_enemies:
            return
        
        target = random.choice(alive_enemies)
        
        if self.is_skill_turn.get(character.id, True):
            self.execute_skill(character, target, 'player')
            self.is_skill_turn[character.id] = False
        else:
            self.execute_attack(character, target, 'player')
            self.is_skill_turn[character.id] = True

    def enemy_action(self, enemy, action_order):
        if not enemy.is_alive():
            return
        
        alive_players = [c for c in self.player_team if c.is_alive()]
        if not alive_players:
            return
        
        target = random.choice(alive_players)
        
        if random.random() < 0.3:
            self.execute_skill(enemy, target, 'enemy')
        else:
            self.execute_attack(enemy, target, 'enemy')

    def check_battle_end(self):
        player_alive = any(c.is_alive() for c in self.player_team)
        enemy_alive = any(e.is_alive() for e in self.enemy_team)
        
        if not player_alive:
            return 'enemy_win'
        if not enemy_alive:
            return 'player_win'
        return None

    def display_battle_status(self):
        self.add_log(f"\n{BOLD}{'='*60}{RESET}")
        self.add_log(f"{BOLD}                   第 {self.turn} 回合{RESET}")
        self.add_log(f"{BOLD}{'='*60}{RESET}")
        
        self.add_log(f"\n{GREEN}【我方队伍】{RESET}")
        for char in self.player_team:
            hp_percent = int(char.current_hp / char.max_hp * 100)
            hp_bar = '█' * (hp_percent // 10) + '░' * (10 - hp_percent // 10)
            status = f"{GREEN}存活{RESET}" if char.is_alive() else f"{RED}阵亡{RESET}"
            self.add_log(
                f"  {char} | HP: {char.current_hp}/{char.max_hp} [{hp_bar}] | {status}"
            )
        
        self.add_log(f"\n{RED}【敌方队伍】{RESET}")
        for enemy in self.enemy_team:
            hp_percent = int(enemy.current_hp / enemy.max_hp * 100)
            hp_bar = '█' * (hp_percent // 10) + '░' * (10 - hp_percent // 10)
            status = f"{GREEN}存活{RESET}" if enemy.is_alive() else f"{RED}阵亡{RESET}"
            self.add_log(
                f"  {enemy} | HP: {enemy.current_hp}/{enemy.max_hp} [{hp_bar}] | {status}"
            )
        
        self.add_log(f"\n{BOLD}{'-'*60}{RESET}")

    def start_battle(self, player_team, difficulty='normal', level=1):
        self.turn = 0
        self.battle_log = []
        self.is_skill_turn = {}
        
        self.player_team = [copy.deepcopy(char) for char in player_team]
        for char in self.player_team:
            char.current_hp = char.max_hp
            char.buffs = []
            char.debuffs = []
            self.is_skill_turn[char.id] = True
        
        enemy_template = ENEMY_TEMPLATE[difficulty]
        self.enemy_team = []
        for template in enemy_template:
            if len(self.enemy_team) < len(self.player_team) + 1:
                self.enemy_team.append(Enemy(template, level))
        
        self.add_log(f"\n{BOLD}{'='*60}{RESET}")
        self.add_log(f"{BOLD}               ⚔️  战斗开始  ⚔️{RESET}")
        self.add_log(f"{BOLD}            难度: {DIFFICULTY_NAMES[difficulty]}  Lv.{level}{RESET}")
        self.add_log(f"{BOLD}{'='*60}{RESET}")
        
        return self.battle_loop()

    def battle_loop(self):
        while True:
            self.turn += 1
            self.display_battle_status()
            
            action_order = self.get_action_order()
            
            for unit, unit_type in action_order:
                if unit_type == 'player':
                    self.player_action(unit, action_order)
                else:
                    self.enemy_action(unit, action_order)
                
                result = self.check_battle_end()
                if result:
                    return self.end_battle(result)

    def end_battle(self, result):
        self.add_log(f"\n{BOLD}{'='*60}{RESET}")
        
        if result == 'player_win':
            self.add_log(f"{BOLD}{GREEN}               🎉  胜利！🎉{RESET}")
            gems_reward = 200
            gold_reward = 500
            self.add_log(f"{GREEN}               获得 {gems_reward} 宝石{RESET}")
            self.add_log(f"{GREEN}               获得 {gold_reward} 金币{RESET}")
        else:
            self.add_log(f"{BOLD}{RED}               💀  战败... 💀{RESET}")
            gems_reward = 50
            gold_reward = 100
            self.add_log(f"{YELLOW}               获得 {gems_reward} 宝石{RESET}")
            self.add_log(f"{YELLOW}               获得 {gold_reward} 金币{RESET}")
        
        self.add_log(f"{BOLD}{'='*60}{RESET}\n")
        
        return result, gems_reward, gold_reward
