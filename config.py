SINGLE_PULL_COST = 100
TEN_PULL_COST = 900

INITIAL_GEMS = 10000
INITIAL_GOLD = 50000

MAX_TEAM_SIZE = 4

RARITY_CONFIG = {
    'SSR': {
        'base_rate': 0.01,
        'soft_pity_start': 50,
        'hard_pity': 80,
        'rate_increase': 0.05,
        'color': '\033[95m'
    },
    'SR': {
        'base_rate': 0.08,
        'soft_pity_start': 10,
        'hard_pity': 20,
        'rate_increase': 0.05,
        'color': '\033[96m'
    },
    'R': {
        'base_rate': 0.30,
        'soft_pity_start': 0,
        'hard_pity': 0,
        'rate_increase': 0,
        'color': '\033[92m'
    },
    'N': {
        'base_rate': 0.61,
        'soft_pity_start': 0,
        'hard_pity': 0,
        'rate_increase': 0,
        'color': '\033[37m'
    }
}

CHARACTERS = {
    'SSR': [
        {
            'id': 'ssr_001',
            'name': '炎龙骑士',
            'rarity': 'SSR',
            'hp': 120,
            'atk': 35,
            'defense': 20,
            'speed': 15,
            'crit_rate': 0.25,
            'crit_damage': 2.0,
            'skill_name': '烈焰斩',
            'skill_damage': 2.5,
            'skill_effect': '对单体造成250%攻击力伤害'
        },
        {
            'id': 'ssr_002',
            'name': '冰霜女王',
            'rarity': 'SSR',
            'hp': 100,
            'atk': 40,
            'defense': 15,
            'speed': 20,
            'crit_rate': 0.30,
            'crit_damage': 2.2,
            'skill_name': '绝对零度',
            'skill_damage': 2.0,
            'skill_effect': '对单体造成200%攻击力伤害，降低目标速度50%持续2回合'
        },
        {
            'id': 'ssr_003',
            'name': '雷霆战神',
            'rarity': 'SSR',
            'hp': 130,
            'atk': 38,
            'defense': 18,
            'speed': 18,
            'crit_rate': 0.28,
            'crit_damage': 2.1,
            'skill_name': '万雷齐发',
            'skill_damage': 1.8,
            'skill_effect': '对单体造成180%攻击力伤害，50%概率眩晕1回合'
        }
    ],
    'SR': [
        {
            'id': 'sr_001',
            'name': '火焰剑士',
            'rarity': 'SR',
            'hp': 90,
            'atk': 28,
            'defense': 15,
            'speed': 16,
            'crit_rate': 0.20,
            'crit_damage': 1.8,
            'skill_name': '火焰突刺',
            'skill_damage': 2.0,
            'skill_effect': '对单体造成200%攻击力伤害'
        },
        {
            'id': 'sr_002',
            'name': '冰霜法师',
            'rarity': 'SR',
            'hp': 75,
            'atk': 32,
            'defense': 12,
            'speed': 18,
            'crit_rate': 0.22,
            'crit_damage': 1.9,
            'skill_name': '冰霜冲击',
            'skill_damage': 1.8,
            'skill_effect': '对单体造成180%攻击力伤害，降低目标速度30%持续1回合'
        },
        {
            'id': 'sr_003',
            'name': '雷电猎人',
            'rarity': 'SR',
            'hp': 85,
            'atk': 30,
            'defense': 14,
            'speed': 17,
            'crit_rate': 0.21,
            'crit_damage': 1.85,
            'skill_name': '闪电箭',
            'skill_damage': 1.9,
            'skill_effect': '对单体造成190%攻击力伤害，40%概率眩晕1回合'
        },
        {
            'id': 'sr_004',
            'name': '守护骑士',
            'rarity': 'SR',
            'hp': 120,
            'atk': 22,
            'defense': 25,
            'speed': 12,
            'crit_rate': 0.15,
            'crit_damage': 1.7,
            'skill_name': '神圣护盾',
            'skill_damage': 1.2,
            'skill_effect': '对单体造成120%攻击力伤害，自身防御提升50%持续1回合'
        }
    ],
    'R': [
        {
            'id': 'r_001',
            'name': '新兵战士',
            'rarity': 'R',
            'hp': 70,
            'atk': 20,
            'defense': 12,
            'speed': 14,
            'crit_rate': 0.15,
            'crit_damage': 1.6,
            'skill_name': '猛击',
            'skill_damage': 1.5,
            'skill_effect': '对单体造成150%攻击力伤害'
        },
        {
            'id': 'r_002',
            'name': '见习法师',
            'rarity': 'R',
            'hp': 55,
            'atk': 24,
            'defense': 10,
            'speed': 15,
            'crit_rate': 0.18,
            'crit_damage': 1.7,
            'skill_name': '火球术',
            'skill_damage': 1.6,
            'skill_effect': '对单体造成160%攻击力伤害'
        },
        {
            'id': 'r_003',
            'name': '弓箭手',
            'rarity': 'R',
            'hp': 60,
            'atk': 22,
            'defense': 11,
            'speed': 16,
            'crit_rate': 0.16,
            'crit_damage': 1.65,
            'skill_name': '精准射击',
            'skill_damage': 1.55,
            'skill_effect': '对单体造成155%攻击力伤害'
        }
    ],
    'N': [
        {
            'id': 'n_001',
            'name': '普通村民',
            'rarity': 'N',
            'hp': 50,
            'atk': 15,
            'defense': 8,
            'speed': 12,
            'crit_rate': 0.10,
            'crit_damage': 1.5,
            'skill_name': '挥拳',
            'skill_damage': 1.3,
            'skill_effect': '对单体造成130%攻击力伤害'
        },
        {
            'id': 'n_002',
            'name': '学徒',
            'rarity': 'N',
            'hp': 45,
            'atk': 18,
            'defense': 7,
            'speed': 13,
            'crit_rate': 0.12,
            'crit_damage': 1.5,
            'skill_name': '魔法飞弹',
            'skill_damage': 1.4,
            'skill_effect': '对单体造成140%攻击力伤害'
        }
    ]
}

ENEMY_TEMPLATE = {
    'easy': [
        {
            'name': '史莱姆',
            'hp': 60,
            'atk': 12,
            'defense': 6,
            'speed': 10,
            'crit_rate': 0.05,
            'crit_damage': 1.3
        },
        {
            'name': '小蝙蝠',
            'hp': 50,
            'atk': 15,
            'defense': 4,
            'speed': 14,
            'crit_rate': 0.08,
            'crit_damage': 1.4
        }
    ],
    'normal': [
        {
            'name': '哥布林战士',
            'hp': 80,
            'atk': 18,
            'defense': 10,
            'speed': 12,
            'crit_rate': 0.10,
            'crit_damage': 1.5
        },
        {
            'name': '野狼',
            'hp': 70,
            'atk': 20,
            'defense': 8,
            'speed': 15,
            'crit_rate': 0.12,
            'crit_damage': 1.6
        }
    ],
    'hard': [
        {
            'name': '石像鬼',
            'hp': 120,
            'atk': 25,
            'defense': 18,
            'speed': 10,
            'crit_rate': 0.15,
            'crit_damage': 1.7
        },
        {
            'name': '暗影刺客',
            'hp': 90,
            'atk': 30,
            'defense': 12,
            'speed': 18,
            'crit_rate': 0.20,
            'crit_damage': 1.8
        }
    ],
    'boss': [
        {
            'name': '炎魔领主',
            'hp': 200,
            'atk': 35,
            'defense': 20,
            'speed': 14,
            'crit_rate': 0.25,
            'crit_damage': 2.0
        }
    ]
}

DIFFICULTY_NAMES = {
    'easy': '简单',
    'normal': '普通',
    'hard': '困难',
    'boss': 'BOSS'
}

RESET = '\033[0m'
BOLD = '\033[1m'
RED = '\033[91m'
GREEN = '\033[92m'
YELLOW = '\033[93m'
BLUE = '\033[94m'
