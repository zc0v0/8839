import os
import sys

def start_gui():
    from gui_app import main as gui_main
    gui_main()

def start_terminal():
    from config import (
        SINGLE_PULL_COST, TEN_PULL_COST, MAX_TEAM_SIZE,
        RESET, BOLD, RED, GREEN, YELLOW, BLUE
    )
    from player import Player
    from gacha import GachaSystem
    from battle import BattleSystem

    def clear_screen():
        os.system('cls' if os.name == 'nt' else 'clear')

    def print_header(title):
        print(f"\n{BOLD}{'='*60}{RESET}")
        print(f"{BOLD}{title:^60}{RESET}")
        print(f"{BOLD}{'='*60}{RESET}\n")

    def press_enter():
        input(f"\n{YELLOW}按回车键继续...{RESET}")

    def gacha_menu(player, gacha):
        while True:
            clear_screen()
            print_header("🎰 抽卡系统 🎰")
            print(player.display_resources())
            print()
            print(gacha.get_pity_info())
            print()
            print("  [1] 单抽 (消耗", SINGLE_PULL_COST, "宝石)")
            print("  [2] 十连抽 (消耗", TEN_PULL_COST, "宝石) - 保底SR以上")
            print("  [3] 查看已拥有角色")
            print("  [0] 返回主菜单")
            print()
            
            choice = input("请选择: ").strip()
            
            if choice == '1':
                result, info = gacha.single_pull(player)
                if result:
                    print()
                    print(f"{BLUE}{'-'*60}{RESET}")
                    print(f"  抽取结果: {result}")
                    print(f"{BLUE}{'-'*60}{RESET}")
                    print(result.display_info())
                    print()
                    print(info)
                else:
                    print(f"\n{info}")
                press_enter()
                
            elif choice == '2':
                results, info = gacha.ten_pull(player)
                if results:
                    print()
                    print(f"{BLUE}{'='*60}{RESET}")
                    print(f"{BOLD}                    十连抽结果{RESET}")
                    print(f"{BLUE}{'='*60}{RESET}")
                    for i, char in enumerate(results):
                        print(f"  [{i+1}] {char}")
                    print(f"{BLUE}{'-'*60}{RESET}")
                    print(info)
                else:
                    print(f"\n{info}")
                press_enter()
                
            elif choice == '3':
                if player.characters:
                    print(player.display_character_list())
                else:
                    print(f"\n{YELLOW}还没有角色，快去抽卡吧！{RESET}")
                press_enter()
                
            elif choice == '0':
                return

    def team_menu(player):
        while True:
            clear_screen()
            print_header("👥 队伍管理 👥")
            print(player.display_team())
            print()
            print("  [1] 添加角色到队伍")
            print("  [2] 从队伍移除角色")
            print("  [3] 查看所有角色详情")
            print("  [0] 返回主菜单")
            print()
            
            choice = input("请选择: ").strip()
            
            if choice == '1':
                available = player.get_available_for_team()
                if not available:
                    print(f"\n{YELLOW}没有可添加的角色，或队伍已满{RESET}")
                    press_enter()
                    continue
                
                if len(player.team) >= MAX_TEAM_SIZE:
                    print(f"\n{YELLOW}队伍已满！最多 {MAX_TEAM_SIZE} 名角色{RESET}")
                    press_enter()
                    continue
                
                print()
                print(player.display_character_list(available))
                print()
                
                try:
                    idx = int(input("请输入要添加的角色编号: ")) - 1
                    if 0 <= idx < len(available):
                        success, msg = player.add_to_team(available[idx])
                        print(f"\n{GREEN}{msg}{RESET}" if success else f"\n{RED}{msg}{RESET}")
                        player.save()
                    else:
                        print(f"\n{RED}无效的编号{RESET}")
                except ValueError:
                    print(f"\n{RED}请输入有效数字{RESET}")
                press_enter()
                
            elif choice == '2':
                if not player.team:
                    print(f"\n{YELLOW}队伍为空{RESET}")
                    press_enter()
                    continue
                
                print()
                for i, char in enumerate(player.team):
                    print(f"  [{i+1}] {char}")
                print()
                
                try:
                    idx = int(input("请输入要移除的角色编号: ")) - 1
                    success, msg = player.remove_from_team(idx)
                    print(f"\n{GREEN}{msg}{RESET}" if success else f"\n{RED}{msg}{RESET}")
                    player.save()
                except (ValueError, IndexError):
                    print(f"\n{RED}无效的编号{RESET}")
                press_enter()
                
            elif choice == '3':
                if player.characters:
                    rarity_order = ['SSR', 'SR', 'R', 'N']
                    sorted_chars = sorted(player.characters, key=lambda c: rarity_order.index(c.rarity))
                    
                    for i, char in enumerate(sorted_chars):
                        print(f"\n{BLUE}[{i+1}]{RESET}")
                        print(char.display_info())
                else:
                    print(f"\n{YELLOW}还没有角色{RESET}")
                press_enter()
                
            elif choice == '0':
                return

    def battle_menu(player):
        while True:
            clear_screen()
            print_header("⚔️ 战斗系统 ⚔️")
            print(player.display_team())
            print()
            
            if not player.team:
                print(f"{YELLOW}请先组建队伍！{RESET}")
                press_enter()
                return
            
            print("  选择难度:")
            print("  [1] 简单 (推荐战力 100+)")
            print("  [2] 普通 (推荐战力 150+)")
            print("  [3] 困难 (推荐战力 200+)")
            print("  [4] BOSS (推荐战力 300+)")
            print("  [0] 返回主菜单")
            print()
            
            choice = input("请选择: ").strip()
            
            difficulty_map = {
                '1': ('easy', 1),
                '2': ('normal', 1),
                '3': ('hard', 1),
                '4': ('boss', 2)
            }
            
            if choice in difficulty_map:
                difficulty, level = difficulty_map[choice]
                
                confirm = input(f"\n{YELLOW}确认开始战斗？(y/n): {RESET}").strip().lower()
                if confirm != 'y':
                    continue
                
                clear_screen()
                battle = BattleSystem()
                result, gems, gold = battle.start_battle(player.team, difficulty, level)
                
                player.gems += gems
                player.gold += gold
                player.battles_fought += 1
                if result == 'player_win':
                    player.wins += 1
                player.save()
                
                press_enter()
                
            elif choice == '0':
                return

    def main_menu():
        player = Player.load()
        gacha = GachaSystem()
        
        while True:
            clear_screen()
            print_header("🎮 抽卡对战游戏 🎮")
            print(player.display_resources())
            print()
            print("  [1] 抽卡系统")
            print("  [2] 队伍管理")
            print("  [3] 战斗系统")
            print("  [4] 角色收藏")
            print("  [0] 退出游戏")
            print()
            
            choice = input("请选择: ").strip()
            
            if choice == '1':
                gacha_menu(player, gacha)
                player.save()
                
            elif choice == '2':
                team_menu(player)
                
            elif choice == '3':
                battle_menu(player)
                
            elif choice == '4':
                clear_screen()
                print_header("📚 角色收藏 📚")
                
                total = len(player.characters)
                ssr = len(player.get_characters_by_rarity('SSR'))
                sr = len(player.get_characters_by_rarity('SR'))
                r = len(player.get_characters_by_rarity('R'))
                n = len(player.get_characters_by_rarity('N'))
                
                print(f"  总计: {total} 个角色")
                print(f"  SSR: {ssr} | SR: {sr} | R: {r} | N: {n}")
                print()
                
                if player.characters:
                    print(player.display_character_list())
                else:
                    print(f"{YELLOW}还没有角色，快去抽卡吧！{RESET}")
                
                press_enter()
                
            elif choice == '0':
                player.save()
                print(f"\n{GREEN}游戏已保存，欢迎下次再来！{RESET}\n")
                sys.exit()

    try:
        main_menu()
    except KeyboardInterrupt:
        print(f"\n\n{YELLOW}游戏已强制退出{RESET}\n")


def main():
    print("="*60)
    print("              🎮 抽卡对战游戏 🎮")
    print("="*60)
    print()
    print("  请选择启动模式:")
    print()
    print("  [1] GUI图形界面 (推荐)")
    print("      - 精美的可视化界面")
    print("      - 动画效果和HP血条")
    print("      - 卡片式角色展示")
    print()
    print("  [2] 终端模式")
    print("      - 纯文本命令行界面")
    print("      - 轻量级，无需图形支持")
    print()
    print("="*60)
    print()
    
    choice = input("请选择 [1/2] (默认1): ").strip()
    
    if choice == '2':
        start_terminal()
    else:
        start_gui()


if __name__ == "__main__":
    main()
