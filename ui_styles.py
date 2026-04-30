COLORS = {
    'bg_dark': '#1a1a2e',
    'bg_medium': '#16213e',
    'bg_light': '#0f3460',
    'accent': '#e94560',
    'accent_hover': '#ff6b8a',
    'gold': '#ffd700',
    'silver': '#c0c0c0',
    'text': '#e8e8e8',
    'text_dark': '#888888',
    'hp_green': '#22c55e',
    'hp_yellow': '#eab308',
    'hp_red': '#ef4444',
    'success': '#22c55e',
    'warning': '#f59e0b',
    'error': '#ef4444',
    'rarity_ssr': '#c084fc',
    'rarity_sr': '#60a5fa',
    'rarity_r': '#4ade80',
    'rarity_n': '#94a3b8',
    'enemy_red': '#ef4444',
    'player_blue': '#3b82f6',
}

FONTS = {
    'title': ('Microsoft YaHei UI', 24, 'bold'),
    'subtitle': ('Microsoft YaHei UI', 16, 'bold'),
    'heading': ('Microsoft YaHei UI', 14, 'bold'),
    'normal': ('Microsoft YaHei UI', 11),
    'normal_bold': ('Microsoft YaHei UI', 11, 'bold'),
    'small': ('Microsoft YaHei UI', 9),
    'tiny': ('Microsoft YaHei UI', 8),
    'game_title': ('Microsoft YaHei UI', 32, 'bold'),
    'button_large': ('Microsoft YaHei UI', 13, 'bold'),
    'button_normal': ('Microsoft YaHei UI', 11),
}

RARITY_COLORS = {
    'SSR': COLORS['rarity_ssr'],
    'SR': COLORS['rarity_sr'],
    'R': COLORS['rarity_r'],
    'N': COLORS['rarity_n'],
}

RARITY_NAMES = {
    'SSR': '传说',
    'SR': '稀有',
    'R': '优秀',
    'N': '普通',
}

DIFFICULTY_DISPLAY = {
    'easy': {'name': '简单', 'color': '#4ade80', 'rec_power': 100},
    'normal': {'name': '普通', 'color': '#facc15', 'rec_power': 150},
    'hard': {'name': '困难', 'color': '#f97316', 'rec_power': 200},
    'boss': {'name': 'BOSS', 'color': '#ef4444', 'rec_power': 300},
}
