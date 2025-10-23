"""Quick test for interactive game mode with preset data.

This is a test version with pre-filled card data for quick testing.
"""
import sys
import os

project_root = os.path.abspath(os.path.join(os.path.dirname(__file__), '..'))
sys.path.insert(0, project_root)

from douzero.env.env import Env
from douzero.evaluation.deep_agent import DeepAgent
from douzero.evaluation.human_agent import HumanAgent, str_to_cards, cards_to_str

# Card display mapping
EnvCard2Str = {3: '3', 4: '4', 5: '5', 6: '6', 7: '7',
               8: '8', 9: '9', 10: '10', 11: 'J', 12: 'Q',
               13: 'K', 14: 'A', 17: '2', 20: 'X', 30: 'D'}

def print_separator():
    print("\n" + "="*70)

def main():
    # Preset configuration for quick testing
    print_separator()
    print("交互式游戏测试 - 1 AI (地主) vs 2 真人 (农民)")
    print_separator()
    
    ai_position = 'landlord'
    model_preset = 'sl'
    
    # Preset cards for testing
    card_play_data = {
        'landlord': [3, 3, 5, 6, 6, 7, 8, 8, 9, 9, 9, 10, 11, 11, 12, 12, 13],
        'landlord_up': [4, 4, 4, 4, 5, 5, 7, 7, 8, 8, 9, 10, 11, 11, 13, 14, 17],
        'landlord_down': [3, 3, 3, 5, 6, 6, 7, 10, 10, 12, 12, 13, 13, 14, 17, 17, 20],
        'three_landlord_cards': [14, 14, 17]
    }
    
    # Add landlord cards
    card_play_data['landlord'].extend(card_play_data['three_landlord_cards'])
    
    print("\n【初始手牌】")
    print(f"地主 (AI, 20张): {' '.join(cards_to_str(sorted(card_play_data['landlord'])))}")
    print(f"地主上家 (真人, 17张): {' '.join(cards_to_str(sorted(card_play_data['landlord_up'])))}")
    print(f"地主下家 (真人, 17张): {' '.join(cards_to_str(sorted(card_play_data['landlord_down'])))}")
    print(f"底牌 (3张): {' '.join(cards_to_str(card_play_data['three_landlord_cards']))}")
    
    # Create environment
    env = Env(objective='adp')
    env.card_play_init(card_play_data)
    
    # Create agents
    print_separator()
    print("【玩家设置】")
    print_separator()
    
    agents = {}
    model_dir = os.path.join('baselines', model_preset)
    
    for position in ['landlord', 'landlord_up', 'landlord_down']:
        if position == ai_position:
            model_path = os.path.join(model_dir, f'{position}.ckpt')
            agents[position] = DeepAgent(position, model_path)
            print(f"  {position:15s}: AI ({model_preset})")
        else:
            agents[position] = HumanAgent(position)
            print(f"  {position:15s}: 真人玩家")
    
    env._env.players = agents
    
    # Game loop
    print_separator()
    print("【游戏开始】")
    print_separator()
    print("\n提示: 真人玩家可以:")
    print("  - 输入序号选择 (如: 0)")
    print("  - 输入牌面选择 (如: 3 3 3)")
    print("  - 输入 'pass' 或回车表示不出")
    
    step_idx = 0
    
    while not env._game_over:
        acting = env._acting_player_position
        infoset = env._game_infoset
        
        print_separator()
        print(f"【第 {step_idx + 1} 步】当前玩家: {acting}")
        print_separator()
        
        # Show current hand
        current_hand = infoset.player_hand_cards.copy()
        current_hand.sort()
        print(f"\n当前手牌 ({len(current_hand)}张): {' '.join(cards_to_str(current_hand))}")
        
        # Show last move
        if infoset.last_move:
            last_move_str = ' '.join(cards_to_str(infoset.last_move))
            print(f"上一手牌: {last_move_str}")
        else:
            print("上一手牌: (无，可以出任意牌)")
        
        # Get action
        if acting == ai_position:
            # AI's turn
            print(f"\n→ AI正在思考...")
            action = agents[acting].act(infoset)
            
            if action:
                action_str = ' '.join(cards_to_str(action))
                print(f"→ AI出牌: 【{action_str}】")
            else:
                print(f"→ AI选择: 【不出 (Pass)】")
            
            input("\n按回车继续...")
        else:
            # Human's turn
            action = agents[acting].act(infoset)
        
        # Execute action
        obs, reward, done, _ = env.step(action)
        
        # Show played cards summary
        if action:
            action_str = ' '.join(cards_to_str(action))
            print(f"\n✓ {acting} 出牌: {action_str}")
        else:
            print(f"\n✓ {acting} 不出")
        
        step_idx += 1
    
    # Game over
    print_separator()
    print("【游戏结束】")
    print_separator()
    
    winner = env._game_winner
    bomb_num = env._game_bomb_num
    
    print(f"\n🎉 获胜方: {winner}")
    print(f"💣 炸弹数量: {bomb_num}")
    print(f"📊 胜利次数: {env._env.num_wins}")
    print(f"📈 得分: {env._env.num_scores}")
    
    # Show final hands
    print_separator()
    print("【最终手牌】")
    print_separator()
    for pos in ['landlord', 'landlord_up', 'landlord_down']:
        hand = env._env.info_sets[pos].player_hand_cards.copy()
        hand.sort()
        if hand:
            hand_str = ' '.join(cards_to_str(hand))
            print(f"  {pos:15s} ({len(hand):2d}张): {hand_str}")
        else:
            print(f"  {pos:15s}: 已出完 ✓")
    
    print_separator()


if __name__ == '__main__':
    main()
