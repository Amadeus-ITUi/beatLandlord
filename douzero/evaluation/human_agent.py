
from douzero.evaluation.random_agent import RandomAgent

EnvCard2Str = {3: '3', 4: '4', 5: '5', 6: '6', 7: '7',
               8: '8', 9: '9', 10: '10', 11: 'J', 12: 'Q',
               13: 'K', 14: 'A', 17: '2', 20: 'X', 30: 'D'}
Str2EnvCard = {v: k for k, v in EnvCard2Str.items()}

def cards_to_str(card_list):
    """Convert integer card list to readable list of strings."""
    return [EnvCard2Str.get(c, str(c)) for c in card_list]

def str_to_cards(card_str_list):
    """Convert string card list to integer list."""
    result = []
    for c in card_str_list:
        c_upper = c.upper()
        if c_upper in Str2EnvCard:
            result.append(Str2EnvCard[c_upper])
        else:
            try:
                result.append(int(c))
            except ValueError:
                raise ValueError(f"无法识别的牌: '{c}'. 请使用: 3-10, J, Q, K, A, 2, X, D")
    return result

class HumanAgent(object):
    """
    An agent that allows a human to play Dou Dizhu via the command line.
    """
    def __init__(self, position):
        self.position = position

    def act(self, infoset):
        """
        The human player chooses an action.
        """
        # Display hand and legal actions
        hand_str = cards_to_str(sorted(infoset.player_hand_cards))
        print(f"\nYour turn, {self.position}!")
        print(f"Your hand: {' '.join(hand_str)}")

        legal_actions_str = [cards_to_str(action) for action in infoset.legal_actions]
        print("Legal actions:")
        for i, action_str in enumerate(legal_actions_str):
            print(f"  {i}: {' '.join(action_str) if action_str else 'Pass'}")

        # Loop until a valid choice is made
        while True:
            try:
                choice_str = input("Choose action by index or by cards (e.g., '3 3 3 4' or 'pass'): ")
                
                if choice_str.lower() == 'pass' or choice_str == '':
                    chosen_action_str = []
                elif choice_str.isdigit():
                    choice_idx = int(choice_str)
                    if 0 <= choice_idx < len(infoset.legal_actions):
                        return infoset.legal_actions[choice_idx]
                    else:
                        print("Invalid index. Please try again.")
                        continue
                else:
                    chosen_action_str = choice_str.split()

                # Convert string action to card integers
                chosen_action_cards = str_to_cards(chosen_action_str)
                
                # Find the matching action in legal_actions
                # We need to be careful about card order.
                # Let's sort both to be sure.
                chosen_action_cards.sort()
                
                found_match = False
                for legal_action in infoset.legal_actions:
                    sorted_legal = sorted(legal_action)
                    if chosen_action_cards == sorted_legal:
                        return legal_action
                
                if not found_match:
                    print("Invalid action. Please choose a legal action from the list.")

            except (ValueError, KeyError) as e:
                print(f"Invalid input: {e}. Please enter cards like '3 4 5' or 'J Q K A'.")
            except Exception as e:
                print(f"An error occurred: {e}")
        
        # Fallback to random agent if something goes wrong, though the loop should prevent this.
        return RandomAgent().act(infoset)
