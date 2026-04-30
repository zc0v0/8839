import random
import copy
from character import Character
from config import (
    CHARACTERS, RARITY_CONFIG, SINGLE_PULL_COST, TEN_PULL_COST,
    RESET, YELLOW, GREEN, BLUE, RED, BOLD
)


class GachaSystem:
    def __init__(self):
        self.pity_counters = {
            'SSR': 0,
            'SR': 0,
            'R': 0
        }

    def get_actual_rate(self, rarity):
        config = RARITY_CONFIG[rarity]
        base_rate = config['base_rate']
        counter = self.pity_counters[rarity]
        
        if config['hard_pity'] > 0 and counter >= config['hard_pity'] - 1:
            return 1.0
        
        if counter >= config['soft_pity_start']:
            additional_rate = (counter - config['soft_pity_start'] + 1) * config['rate_increase']
            return min(base_rate + additional_rate, 1.0)
        
        return base_rate

    def reset_pity(self, rarity):
        self.pity_counters[rarity] = 0
        if rarity == 'SSR':
            self.pity_counters['SR'] = 0
            self.pity_counters['R'] = 0
        elif rarity == 'SR':
            self.pity_counters['R'] = 0

    def increment_pity(self, excluded_rarity=None):
        for rarity in ['SSR', 'SR', 'R']:
            if rarity != excluded_rarity:
                self.pity_counters[rarity] += 1

    def roll_single(self):
        ssr_rate = self.get_actual_rate('SSR')
        sr_rate = self.get_actual_rate('SR')
        r_rate = RARITY_CONFIG['R']['base_rate']
        
        roll = random.random()
        
        if roll < ssr_rate:
            rarity = 'SSR'
            self.reset_pity('SSR')
        elif roll < ssr_rate + sr_rate:
            rarity = 'SR'
            self.reset_pity('SR')
            self.pity_counters['SSR'] += 1
        elif roll < ssr_rate + sr_rate + r_rate:
            rarity = 'R'
            self.reset_pity('R')
            self.pity_counters['SSR'] += 1
            self.pity_counters['SR'] += 1
        else:
            rarity = 'N'
            self.increment_pity()
        
        characters = CHARACTERS[rarity]
        char_data = random.choice(characters)
        return Character(char_data)

    def single_pull(self, player):
        if player.gems < SINGLE_PULL_COST:
            return None, f"{RED}宝石不足！需要 {SINGLE_PULL_COST} 宝石{RESET}"
        
        player.gems -= SINGLE_PULL_COST
        character = self.roll_single()
        player.add_character(character)
        
        pity_info = self.get_pity_info()
        return character, pity_info

    def ten_pull(self, player):
        if player.gems < TEN_PULL_COST:
            return None, f"{RED}宝石不足！需要 {TEN_PULL_COST} 宝石{RESET}"
        
        player.gems -= TEN_PULL_COST
        results = []
        guaranteed_sr = False
        
        for i in range(10):
            if i == 9 and not guaranteed_sr:
                ssr_rate = self.get_actual_rate('SSR')
                roll = random.random()
                if roll < ssr_rate:
                    rarity = 'SSR'
                    self.reset_pity('SSR')
                else:
                    rarity = 'SR'
                    self.reset_pity('SR')
                    self.pity_counters['SSR'] += 1
                
                characters = CHARACTERS[rarity]
                char_data = random.choice(characters)
                character = Character(char_data)
            else:
                character = self.roll_single()
                if character.rarity in ['SSR', 'SR']:
                    guaranteed_sr = True
            
            results.append(character)
            player.add_character(character)
        
        pity_info = self.get_pity_info()
        return results, pity_info

    def get_pity_info(self):
        info = []
        for rarity in ['SSR', 'SR']:
            config = RARITY_CONFIG[rarity]
            counter = self.pity_counters[rarity]
            actual_rate = self.get_actual_rate(rarity)
            
            if config['hard_pity'] > 0:
                remaining = config['hard_pity'] - counter
                info.append(
                    f"{config['color']}{rarity}{RESET}: 已抽 {counter} 次, "
                    f"当前概率 {int(actual_rate * 100)}%, "
                    f"保底剩余 {remaining} 次"
                )
            else:
                info.append(
                    f"{config['color']}{rarity}{RESET}: 已抽 {counter} 次, "
                    f"当前概率 {int(actual_rate * 100)}%"
                )
        return '\n'.join(info)
