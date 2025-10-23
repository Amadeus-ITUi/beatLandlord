"""Interactive game mode: 1 AI vs 2 Human players.

This script allows you to play Dou Dizhu with one AI agent and two human players.
At the start, you specify which position the AI controls and input the AI's cards
and the three landlord cards. The two human players keep their cards private and
input their plays during the game.

Usage:
    python examples\run_interactive_game.py [--ai_position landlord/landlord_up/landlord_down]
    
Note: Only the AI's cards need to be input at the start. Human players know their
own cards and input them during play.
"""
import sys
import os
import argparse

# Add the project root to sys.path
project_root = os.path.abspath(os.path.join(os.path.dirname(__file__), '..'))
sys.path.insert(0, project_root)

try:
    from douzero.env.env import Env
    from douzero.evaluation.deep_agent import DeepAgent
    from douzero.evaluation.human_agent import HumanAgent, str_to_cards, cards_to_str
except Exception:
    print('Failed to import douzero package. Make sure you run this from the repository root or install the package (pip install -e .)')
    raise


# Card display mapping
EnvCard2Str = {3: '3', 4: '4', 5: '5', 6: '6', 7: '7',
               8: '8', 9: '9', 10: '10', 11: 'J', 12: 'Q',
               13: 'K', 14: 'A', 17: '2', 20: 'X', 30: 'D'}


def get_move_type_name(move_type_code):
    """Get human-readable name for move type."""
    from douzero.env.utils import (TYPE_0_PASS, TYPE_1_SINGLE, TYPE_2_PAIR, 
                                    TYPE_3_TRIPLE, TYPE_4_BOMB, TYPE_5_KING_BOMB,
                                    TYPE_6_3_1, TYPE_7_3_2, TYPE_8_SERIAL_SINGLE,
                                    TYPE_9_SERIAL_PAIR, TYPE_10_SERIAL_TRIPLE,
                                    TYPE_11_SERIAL_3_1, TYPE_12_SERIAL_3_2,
                                    TYPE_13_4_2, TYPE_14_4_22)
    
    type_names = {
        TYPE_0_PASS: "Pass",
        TYPE_1_SINGLE: "单张",
        TYPE_2_PAIR: "对子",
        TYPE_3_TRIPLE: "三张",
        TYPE_4_BOMB: "炸弹",
        TYPE_5_KING_BOMB: "王炸",
        TYPE_6_3_1: "三带一",
        TYPE_7_3_2: "三带二",
        TYPE_8_SERIAL_SINGLE: "顺子",
        TYPE_9_SERIAL_PAIR: "连对",
        TYPE_10_SERIAL_TRIPLE: "飞机",
        TYPE_11_SERIAL_3_1: "飞机带单",
        TYPE_12_SERIAL_3_2: "飞机带对",
        TYPE_13_4_2: "四带二",
        TYPE_14_4_22: "四带两对",
    }
    return type_names.get(move_type_code, f"未知类型({move_type_code})")


def get_primary_card_value(cards, move_type):
    """Get the primary card value for comparison."""
    from douzero.env.utils import (TYPE_1_SINGLE, TYPE_2_PAIR, TYPE_3_TRIPLE,
                                    TYPE_4_BOMB, TYPE_5_KING_BOMB, TYPE_6_3_1,
                                    TYPE_7_3_2, TYPE_8_SERIAL_SINGLE, TYPE_9_SERIAL_PAIR,
                                    TYPE_10_SERIAL_TRIPLE, TYPE_11_SERIAL_3_1,
                                    TYPE_12_SERIAL_3_2, TYPE_13_4_2, TYPE_14_4_22)
    
    # For most types, the primary card is determined by the type
    move_type_code = move_type['type']
    
    if move_type_code == TYPE_1_SINGLE:
        return cards[0]
    elif move_type_code == TYPE_2_PAIR:
        return cards[0]
    elif move_type_code in [TYPE_3_TRIPLE, TYPE_6_3_1, TYPE_7_3_2]:
        # For three-of-a-kind variants, find the card that appears 3 times
        from collections import Counter
        counts = Counter(cards)
        for card, count in counts.items():
            if count == 3:
                return card
        return cards[0]
    elif move_type_code == TYPE_4_BOMB:
        return cards[0]
    elif move_type_code == TYPE_5_KING_BOMB:
        return 100  # King bomb is always highest
    elif move_type_code in [TYPE_8_SERIAL_SINGLE, TYPE_9_SERIAL_PAIR, 
                           TYPE_10_SERIAL_TRIPLE, TYPE_11_SERIAL_3_1, 
                           TYPE_12_SERIAL_3_2]:
        # For serial types, return the smallest card (they're sorted)
        return cards[0]
    elif move_type_code in [TYPE_13_4_2, TYPE_14_4_22]:
        # Four-with-two variants - find the card that appears 4 times
        from collections import Counter
        counts = Counter(cards)
        for card, count in counts.items():
            if count == 4:
                return card
        return cards[0]
    else:
        return cards[0]


def print_separator():
    """Print a visual separator."""
    print("\n" + "="*70)


def print_game_state(env):
    """Print current game state including all hands and played cards."""
    print_separator()
    print("【当前游戏状态】")
    print_separator()
    
    for pos in ['landlord', 'landlord_up', 'landlord_down']:
        hand = env._env.info_sets[pos].player_hand_cards.copy()
        hand.sort()
        hand_str = ' '.join(cards_to_str(hand))
        num_cards = len(hand)
        print(f"  {pos:15s} ({num_cards:2d}张): {hand_str}")
    
    print("\n【已出的牌】")
    for pos in ['landlord', 'landlord_up', 'landlord_down']:
        played = env._env.played_cards[pos]
        if played:
            played_str = ' '.join(cards_to_str(played))
            print(f"  {pos:15s}: {played_str}")
        else:
            print(f"  {pos:15s}: (还未出牌)")
    print_separator()


def get_cards_input(prompt, expected_count=None):
    """Get card input from user with validation."""
    while True:
        try:
            cards_str = input(prompt).strip()
            if not cards_str:
                print("输入不能为空，请重新输入。")
                continue
            
            cards_list = str_to_cards(cards_str.split())
            
            if expected_count is not None and len(cards_list) != expected_count:
                print(f"需要输入{expected_count}张牌，但您输入了{len(cards_list)}张。请重新输入。")
                continue
            
            return cards_list
        except (ValueError, KeyError) as e:
            print(f"输入错误: {e}. 请使用格式如: 3 4 5 J Q K A 2 X D")


def setup_game():
    """Interactive game setup: choose AI position and input AI's hand."""
    print_separator()
    print("欢迎来到斗地主 - 1AI vs 2真人模式!")
    print_separator()
    
    # Step 1: Choose AI model first
    print("\n【步骤1/4】选择AI使用的模型:")
    print("  1. sl (监督学习模型)")
    print("  2. douzero_ADP (DouZero ADP模型)")
    print("  3. douzero_WP (DouZero WP模型)")
    
    while True:
        choice = input("\n请输入选项 (1/2/3，默认为1): ").strip() or '1'
        if choice == '1':
            model_preset = 'sl'
            break
        elif choice == '2':
            model_preset = 'douzero_ADP'
            break
        elif choice == '3':
            model_preset = 'douzero_WP'
            break
        else:
            print("无效选择，请输入 1、2 或 3。")
    
    print(f"✓ AI模型: {model_preset}")
    
    # Step 2: Input AI's cards
    print_separator()
    print("【步骤2/4】输入AI的手牌")
    print("提示: 使用空格分隔牌，例如: 3 3 3 4 5 6 7 8 9 10 J Q K A 2 X D")
    print("      3-10为数字牌, J Q K A 2 为牌面, X为小王, D为大王")
    print_separator()
    
    print("\n提示: 请先输入AI的手牌（地主20张或农民17张）")
    while True:
        ai_cards_str = input("请输入AI的手牌: ").strip()
        if not ai_cards_str:
            print("输入不能为空，请重新输入。")
            continue
        
        try:
            ai_cards = str_to_cards(ai_cards_str.split())
            if len(ai_cards) == 20:
                print(f"✓ AI手牌(20张): {' '.join(cards_to_str(sorted(ai_cards)))}")
                ai_card_count = 20
                break
            elif len(ai_cards) == 17:
                print(f"✓ AI手牌(17张): {' '.join(cards_to_str(sorted(ai_cards)))}")
                ai_card_count = 17
                break
            else:
                print(f"AI手牌应该是17张(农民)或20张(地主)，您输入了{len(ai_cards)}张，请重新输入。")
        except Exception as e:
            print(f"输入错误: {e}")
    
    # Step 3: Choose AI position based on card count
    print_separator()
    print("【步骤3/4】选择AI控制的位置:")
    
    if ai_card_count == 20:
        print("\n您输入了20张牌，AI必须是地主")
        ai_position = 'landlord'
        print(f"✓ AI位置: {ai_position} (地主)")
    elif ai_card_count == 17:
        print("\n您输入了17张牌，AI可以是:")
        print("  1. landlord_up (地主上家/农民)")
        print("  2. landlord_down (地主下家/农民)")
        
        while True:
            choice = input("\n请输入选项 (1/2): ").strip()
            if choice == '1':
                ai_position = 'landlord_up'
                break
            elif choice == '2':
                ai_position = 'landlord_down'
                break
            else:
                print("无效选择，请输入 1 或 2。")
        
        print(f"✓ AI位置: {ai_position}")
    
    # Step 4: Input three landlord cards
    print_separator()
    print("【步骤4/4】输入3张地主牌")
    print_separator()
    
    three_landlord_cards = get_cards_input("\n请输入3张地主牌: ", expected_count=3)
    print(f"✓ 地主牌: {' '.join(cards_to_str(three_landlord_cards))}")
    
    # If AI is landlord, add the three cards to AI's hand
    if ai_position == 'landlord':
        if ai_card_count == 17:
            print("\n提示: 您输入的AI是地主但只有17张牌，将自动加上3张地主牌")
            ai_cards.extend(three_landlord_cards)
            print(f"✓ AI(地主)最终手牌(20张): {' '.join(cards_to_str(sorted(ai_cards)))}")
        else:
            print(f"✓ AI(地主)手牌包含地主牌(20张): {' '.join(cards_to_str(sorted(ai_cards)))}")
    
    print_separator()
    print("【真人玩家手牌】")
    print("提示: 真人玩家请自己记住手中的牌，游戏过程中根据实际手牌出牌")
    print("      程序不会验证真人玩家手牌的准确性，请诚实游戏")
    
    # Determine human positions
    all_positions = ['landlord', 'landlord_up', 'landlord_down']
    human_positions = [pos for pos in all_positions if pos != ai_position]
    
    print(f"\n真人玩家1: {human_positions[0]}")
    print(f"真人玩家2: {human_positions[1]}")
    
    if 'landlord' in human_positions:
        landlord_pos = 'landlord'
        print(f"\n地主({landlord_pos})的牌:")
        print(f"  - 请自己数17张初始手牌 + 3张地主牌({' '.join(cards_to_str(three_landlord_cards))}) = 共20张")
    else:
        for pos in human_positions:
            print(f"\n{pos}的牌:")
            print(f"  - 请自己数17张手牌")
    
    input("\n所有玩家确认手牌后，按回车开始游戏...")
    
    return ai_position, model_preset, ai_cards, three_landlord_cards


def main():
    parser = argparse.ArgumentParser(description='Interactive game: 1 AI vs 2 Humans')
    parser.add_argument('--ai_position', type=str, default=None,
                        choices=['landlord', 'landlord_up', 'landlord_down'],
                        help="Position controlled by AI (if not provided, will ask interactively)")
    parser.add_argument('--model_preset', type=str, default='sl',
                        choices=['sl', 'douzero_ADP', 'douzero_WP'],
                        help="AI model to use")
    args = parser.parse_args()
    
    # Setup game
    setup_result = setup_game()
    if setup_result is None:
        print("游戏设置失败，退出。")
        return
    
    ai_position, model_preset, ai_cards, three_landlord_cards = setup_result
    
    # Override with command line args if provided
    if args.ai_position:
        ai_position = args.ai_position
    if args.model_preset:
        model_preset = args.model_preset
    
    # Create environment (we won't use real card initialization, just simulate)
    # Since we don't know human players' cards, we use a special HumanOnlyAgent
    env = Env(objective='adp')
    
    # We need to create a mock card distribution for the environment
    # but human players will input their actual cards during play
    print_separator()
    print("【创建玩家】")
    print_separator()
    
    agents = {}
    model_dir = os.path.join('baselines', model_preset)
    
    for position in ['landlord', 'landlord_up', 'landlord_down']:
        if position == ai_position:
            model_path = os.path.join(model_dir, f'{position}.ckpt')
            if not os.path.exists(model_path):
                print(f"警告: 模型文件不存在 {model_path}，使用默认sl模型")
                model_path = os.path.join('baselines', 'sl', f'{position}.ckpt')
            
            agents[position] = DeepAgent(position, model_path)
            print(f"  {position:15s}: AI ({model_preset})")
        else:
            agents[position] = HumanAgent(position)
            print(f"  {position:15s}: 真人玩家")
    
    # Create a special game state tracker that doesn't verify human cards
    game_state = GameStateTracker(ai_position, ai_cards, three_landlord_cards)
    
    # Game loop
    print_separator()
    print("【游戏开始】")
    print_separator()
    print("\n游戏规则提示:")
    print("  - 地主先出牌")
    print("  - 真人玩家根据自己的实际手牌出牌")
    print("  - 可以输入序号或直接输入牌面")
    print("  - 输入 'pass' 或回车表示不出")
    print("  - AI会自动出牌并显示")
    
    step_idx = 0
    current_player = 'landlord'  # Always start with landlord
    last_move = []
    last_move_dict = {'landlord': [], 'landlord_up': [], 'landlord_down': []}
    played_cards = {'landlord': [], 'landlord_up': [], 'landlord_down': []}
    last_player_with_move = None  # Track who played the last non-pass move
    consecutive_passes = 0  # Track consecutive passes
    
    while not game_state.is_game_over():
        print_separator()
        print(f"【第 {step_idx + 1} 步】当前玩家: {current_player}")
        print_separator()
        
        # Show last move
        if last_move:
            last_move_str = ' '.join(cards_to_str(last_move))
            print(f"\n上一手牌: {last_move_str} (由 {last_player_with_move} 打出)")
        else:
            print("\n上一手牌: (无，可以出任意牌)")
        
        # Get action
        if current_player == ai_position:
            # AI's turn
            current_hand = game_state.get_hand(current_player)
            print(f"\nAI当前手牌 ({len(current_hand)}张): {' '.join(cards_to_str(sorted(current_hand)))}")
            
            # Get legal actions based on last move
            legal_actions = game_state.get_legal_actions(current_hand, last_move)
            
            # Create a mock infoset for AI
            infoset = create_mock_infoset(current_player, current_hand, legal_actions, 
                                         last_move, last_move_dict, played_cards, 
                                         game_state.get_card_counts())
            
            print(f"\n→ AI正在思考...")
            action = agents[current_player].act(infoset)
            
            if action:
                action_str = ' '.join(cards_to_str(action))
                print(f"→ AI出牌: 【{action_str}】")
            else:
                print(f"→ AI选择: 【不出 (Pass)】")
            
            input("\n按回车继续...")
        else:
            # Human's turn
            current_hand = game_state.get_hand(current_player)
            print(f"\n{current_player} 请出牌")
            print(f"提示: 您应该有 {len(current_hand)} 张牌")
            
            # Since we don't know human's actual cards, we can't generate legal actions
            # Just provide general guidance
            print(f"\n根据上一手牌，您可以出:")
            if not last_move:
                print("  - 任意牌型（单、对、三张、三带一、三带二、顺子、连对等）")
            else:
                last_move_str = ' '.join(cards_to_str(last_move))
                print(f"  - 能够压过 [{last_move_str}] 的牌")
                print(f"  - 或者炸弹、王炸")
                print(f"  - 或者选择 Pass (不出)")
            
            # Get human input
            while True:
                try:
                    choice_str = input("\n请输入要出的牌 (如: 3 3 3 或 3 3 3 4 或 pass): ").strip()
                    
                    if choice_str.lower() == 'pass' or choice_str == '':
                        if len(last_move) == 0:
                            print("❌ 没有上一手牌时必须出牌，不能Pass")
                            continue
                        action = []
                        break
                    else:
                        # Parse the input
                        action = str_to_cards(choice_str.split())
                        action.sort()
                        
                        # Basic validation - check if it's a valid card type
                        from douzero.env import move_detector as md
                        from douzero.env.utils import (TYPE_15_WRONG, TYPE_4_BOMB, 
                                                       TYPE_5_KING_BOMB)
                        move_type = md.get_move_type(action)
                        
                        if move_type['type'] == TYPE_15_WRONG:
                            print(f"❌ 无效的牌型: {' '.join(cards_to_str(action))}")
                            print("提示: 请检查牌型是否正确（如: 单、对、三张、三带一、顺子等）")
                            continue
                        
                        # If there's a last move, check if current action can beat it
                        if last_move:
                            last_type = md.get_move_type(last_move)
                            
                            # Check if it's a bomb or rocket
                            if move_type['type'] in [TYPE_4_BOMB, TYPE_5_KING_BOMB]:
                                # Bombs can beat most things
                                if last_type['type'] == TYPE_5_KING_BOMB:
                                    print("❌ 王炸无法被压过")
                                    continue
                                elif last_type['type'] == TYPE_4_BOMB:
                                    # Check if current bomb is bigger
                                    if action[0] <= last_move[0]:
                                        print(f"❌ 您的炸弹 {' '.join(cards_to_str(action))} 不够大")
                                        continue
                                # Bomb is valid
                                break
                            
                            # Not a bomb, must be same type
                            if move_type['type'] != last_type['type']:
                                print(f"❌ 牌型不匹配: 上家出的是 {get_move_type_name(last_type['type'])}, 您出的是 {get_move_type_name(move_type['type'])}")
                                print("提示: 您可以出炸弹，或者选择 Pass")
                                continue
                            
                            # Same type, check if bigger
                            # For most types, compare the primary card
                            if move_type.get('len') != last_type.get('len'):
                                print(f"❌ 牌型长度不匹配")
                                continue
                            
                            # Simple comparison - check if primary card is bigger
                            current_val = get_primary_card_value(action, move_type)
                            last_val = get_primary_card_value(last_move, last_type)
                            
                            if current_val <= last_val:
                                print(f"❌ 您的牌不够大: {' '.join(cards_to_str(action))} <= {' '.join(cards_to_str(last_move))}")
                                continue
                        
                        # Action is valid
                        print(f"✓ 出牌: {' '.join(cards_to_str(action))}")
                        break
                        
                except Exception as e:
                    print(f"❌ 输入错误: {e}")
                    print("提示: 请使用正确的牌面格式，如: 3 4 5 或 J Q K A")
                    continue
            
        # Update game state
        game_state.play_card(current_player, action)
        
        # Update tracking variables
        if action:
            # Player played a card
            last_move = action
            last_move_dict[current_player] = action
            played_cards[current_player].extend(action)
            last_player_with_move = current_player
            consecutive_passes = 0
        else:
            # Player passed
            consecutive_passes += 1
            
            # If two consecutive passes, clear last_move (next player can play anything)
            if consecutive_passes >= 2:
                print(f"\n💡 提示: 连续两家Pass，出牌权回到 {last_player_with_move}，可以出任意牌")
                last_move = []
                consecutive_passes = 0
        
        # Show played card summary
        if action:
            action_str = ' '.join(cards_to_str(action))
            print(f"\n✓ {current_player} 出牌: {action_str}")
        else:
            print(f"\n✓ {current_player} 不出")
        
        # Move to next player
        if current_player == 'landlord':
            current_player = 'landlord_down'
        elif current_player == 'landlord_down':
            current_player = 'landlord_up'
        else:
            current_player = 'landlord'
        
        step_idx += 1
    
    # Game over
    print_separator()
    print("【游戏结束】")
    print_separator()
    
    winner = game_state.get_winner()
    print(f"\n🎉 获胜方: {winner}")
    
    print_separator()
    print("感谢游玩!")
    print_separator()


class GameStateTracker:
    """Track game state without knowing all cards."""
    def __init__(self, ai_position, ai_cards, three_landlord_cards):
        self.ai_position = ai_position
        self.hands = {
            ai_position: ai_cards.copy()
        }
        self.three_landlord_cards = three_landlord_cards
        
        # Initialize other positions with unknown card counts
        all_positions = ['landlord', 'landlord_up', 'landlord_down']
        for pos in all_positions:
            if pos != ai_position:
                if pos == 'landlord':
                    # Landlord has 20 cards (17 + 3)
                    self.hands[pos] = list(range(20))  # Placeholder
                else:
                    # Farmers have 17 cards
                    self.hands[pos] = list(range(17))  # Placeholder
    
    def get_hand(self, position):
        return self.hands[position]
    
    def play_card(self, position, cards):
        if position == self.ai_position:
            # Remove from AI's hand
            for card in cards:
                self.hands[position].remove(card)
        else:
            # Just decrease count for human
            for _ in cards:
                if self.hands[position]:
                    self.hands[position].pop()
    
    def is_game_over(self):
        for hand in self.hands.values():
            if len(hand) == 0:
                return True
        return False
    
    def get_winner(self):
        for pos, hand in self.hands.items():
            if len(hand) == 0:
                if pos == 'landlord':
                    return 'landlord'
                else:
                    return 'farmer'
        return 'unknown'
    
    def get_card_counts(self):
        return {pos: len(hand) for pos, hand in self.hands.items()}
    
    def get_legal_actions(self, hand, last_move):
        """Generate legal actions based on current hand and last move."""
        from douzero.env.move_generator import MovesGener
        from douzero.env import move_detector as md
        from douzero.env import move_selector as ms
        
        mg = MovesGener(hand)
        
        if not last_move:
            # Can play anything
            return mg.gen_moves()
        
        # Get move type
        rival_type = md.get_move_type(last_move)
        rival_move_type = rival_type['type']
        rival_move_len = rival_type.get('len', 1)
        
        moves = []
        
        if rival_move_type == md.TYPE_0_PASS:
            moves = mg.gen_moves()
        elif rival_move_type == md.TYPE_1_SINGLE:
            all_moves = mg.gen_type_1_single()
            moves = ms.filter_type_1_single(all_moves, last_move)
        elif rival_move_type == md.TYPE_2_PAIR:
            all_moves = mg.gen_type_2_pair()
            moves = ms.filter_type_2_pair(all_moves, last_move)
        elif rival_move_type == md.TYPE_3_TRIPLE:
            all_moves = mg.gen_type_3_triple()
            moves = ms.filter_type_3_triple(all_moves, last_move)
        elif rival_move_type == md.TYPE_4_BOMB:
            all_moves = mg.gen_type_4_bomb() + mg.gen_type_5_king_bomb()
            moves = ms.filter_type_4_bomb(all_moves, last_move)
        elif rival_move_type == md.TYPE_5_KING_BOMB:
            moves = []
        elif rival_move_type == md.TYPE_6_3_1:
            all_moves = mg.gen_type_6_3_1()
            moves = ms.filter_type_6_3_1(all_moves, last_move)
        elif rival_move_type == md.TYPE_7_3_2:
            all_moves = mg.gen_type_7_3_2()
            moves = ms.filter_type_7_3_2(all_moves, last_move)
        elif rival_move_type == md.TYPE_8_SERIAL_SINGLE:
            all_moves = mg.gen_type_8_serial_single(repeat_num=rival_move_len)
            moves = ms.filter_type_8_serial_single(all_moves, last_move)
        elif rival_move_type == md.TYPE_9_SERIAL_PAIR:
            all_moves = mg.gen_type_9_serial_pair(repeat_num=rival_move_len)
            moves = ms.filter_type_9_serial_pair(all_moves, last_move)
        elif rival_move_type == md.TYPE_10_SERIAL_TRIPLE:
            all_moves = mg.gen_type_10_serial_triple(repeat_num=rival_move_len)
            moves = ms.filter_type_10_serial_triple(all_moves, last_move)
        elif rival_move_type == md.TYPE_11_SERIAL_3_1:
            all_moves = mg.gen_type_11_serial_3_1(repeat_num=rival_move_len)
            moves = ms.filter_type_11_serial_3_1(all_moves, last_move)
        elif rival_move_type == md.TYPE_12_SERIAL_3_2:
            all_moves = mg.gen_type_12_serial_3_2(repeat_num=rival_move_len)
            moves = ms.filter_type_12_serial_3_2(all_moves, last_move)
        elif rival_move_type == md.TYPE_13_4_2:
            all_moves = mg.gen_type_13_4_2()
            moves = ms.filter_type_13_4_2(all_moves, last_move)
        elif rival_move_type == md.TYPE_14_4_22:
            all_moves = mg.gen_type_14_4_22()
            moves = ms.filter_type_14_4_22(all_moves, last_move)
        
        # Add bombs
        if rival_move_type not in [md.TYPE_0_PASS, md.TYPE_4_BOMB, md.TYPE_5_KING_BOMB]:
            moves = moves + mg.gen_type_4_bomb() + mg.gen_type_5_king_bomb()
        
        # Add pass option
        if len(last_move) != 0:
            moves = moves + [[]]
        
        return moves


def create_mock_infoset(position, hand, legal_actions, last_move, last_move_dict, 
                        played_cards, card_counts):
    """Create a mock infoset for AI decision making."""
    class MockInfoSet:
        def __init__(self):
            self.player_position = position
            self.player_hand_cards = hand
            self.legal_actions = legal_actions
            self.last_move = last_move
            self.last_move_dict = last_move_dict
            self.played_cards = played_cards
            self.num_cards_left_dict = card_counts
            self.other_hand_cards = []  # Unknown
            self.bomb_num = 0
            self.card_play_action_seq = []  # Simplified
            self.three_landlord_cards = []
            self.all_handcards = {}
    
    return MockInfoSet()


if __name__ == '__main__':
    main()
