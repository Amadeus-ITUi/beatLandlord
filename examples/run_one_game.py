"""Run one game with DeepAgent as landlord and random agents as peasants.

This example demonstrates how to load a pretrained ckpt and use
`DeepAgent` to pick actions inside the provided GameEnv.

Usage:
    python examples\run_one_game.py [path_to_landlord_ckpt]

If the ckpt path is not provided or loading fails, the script will
fall back to using a random agent for all players.
"""
import sys
import os
import argparse

try:
    # Prefer using local package imports from repo
    from douzero.env.env import Env
    from douzero.evaluation.deep_agent import DeepAgent
    from douzero.evaluation.random_agent import RandomAgent
except Exception:
    # If imports fail, print helpful message and exit
    print('Failed to import douzero package. Make sure you run this from the repository root or install the package (pip install -e .)')
    raise


def main():
    parser = argparse.ArgumentParser(description='Run one example game with customizable agents')
    parser.add_argument('--landlord', type=str, default='baselines/sl/landlord.ckpt',
                        help="Path to landlord ckpt or 'random' or 'rlcard'")
    parser.add_argument('--landlord_up', type=str, default='baselines/sl/landlord_up.ckpt',
                        help="Path to landlord_up ckpt or 'random' or 'rlcard'")
    parser.add_argument('--landlord_down', type=str, default='baselines/sl/landlord_down.ckpt',
                        help="Path to landlord_down ckpt or 'random' or 'rlcard'")
    parser.add_argument('--preset', type=str, default='',
                        help="Optional preset name under baselines (e.g. douzero_ADP, douzero_WP, sl) to load all three models")
    args = parser.parse_args()

    # If preset is provided, override the three paths
    if args.preset:
        preset_dir = os.path.join('baselines', args.preset)
        args.landlord = os.path.join(preset_dir, 'landlord.ckpt')
        args.landlord_up = os.path.join(preset_dir, 'landlord_up.ckpt')
        args.landlord_down = os.path.join(preset_dir, 'landlord_down.ckpt')

    # Create an env (objective doesn't affect action selection)
    env = Env(objective='adp')
    obs = env.reset()

    # mapping for pretty printing
    EnvCard2Str = {3: '3', 4: '4', 5: '5', 6: '6', 7: '7',
                   8: '8', 9: '9', 10: '10', 11: 'J', 12: 'Q',
                   13: 'K', 14: 'A', 17: '2', 20: 'X', 30: 'D'}

    def cards_to_str(card_list):
        """Convert integer card list to readable list of strings."""
        return [EnvCard2Str.get(c, str(c)) for c in card_list]

    # Helper to create agent from argument
    def make_agent(position, arg_str):
        # arg_str can be 'random', 'rlcard', or a path
        if arg_str == 'random':
            print(f"Using RandomAgent for {position}")
            return RandomAgent()
        if arg_str == 'rlcard':
            try:
                from douzero.evaluation.rlcard_agent import RLCardAgent
                print(f"Using RLCardAgent for {position}")
                return RLCardAgent(position)
            except Exception:
                print(f"RLCardAgent unavailable, falling back to RandomAgent for {position}")
                return RandomAgent()

        # otherwise treat as path
        if arg_str and os.path.exists(arg_str):
            try:
                agent = DeepAgent(position, arg_str)
                print(f"Loaded DeepAgent for {position} from {arg_str}")
                return agent
            except Exception as e:
                print(f"Failed to load ckpt for {position} from {arg_str}, error: {e}. Falling back to RandomAgent.")
                return RandomAgent()

        # fallback
        print(f"No valid model for {position} ({arg_str}), using RandomAgent")
        return RandomAgent()

    landlord_agent = make_agent('landlord', args.landlord)
    agent_up = make_agent('landlord_up', args.landlord_up)
    agent_down = make_agent('landlord_down', args.landlord_down)

    # Replace GameEnv players with our agents
    env._env.players = {'landlord': landlord_agent,
                        'landlord_up': agent_up,
                        'landlord_down': agent_down}

    # Print initial hands for all players (readable)
    print('\nInitial hands:')
    for pos in ['landlord', 'landlord_up', 'landlord_down']:
        hand = env._env.info_sets[pos].player_hand_cards.copy()
        hand.sort()
        print(f"  {pos}: {cards_to_str(hand)}")
    print('\nStart playing...')

    # Play until game over, printing detailed info each step
    step_idx = 0
    while not env._game_over:
        acting = env._acting_player_position
        infoset = env._game_infoset

        # Print current step and acting player hand before action
        print(f"\nStep {step_idx}: acting_player = {acting}")
        pre_hand = infoset.player_hand_cards.copy()
        pre_hand.sort()
        print(f"  hand before action ({acting}): {cards_to_str(pre_hand)}")
        # pretty-print legal actions
        pretty_legal = [cards_to_str(a) for a in infoset.legal_actions]
        print(f"  legal_actions ({len(infoset.legal_actions)}): {pretty_legal}")

        if acting == 'landlord':
            action = landlord_agent.act(infoset)
        elif acting == 'landlord_up':
            action = agent_up.act(infoset)
        else:
            action = agent_down.act(infoset)

        # Determine if the returned action is the same object as one of
        # the entries in infoset.legal_actions (identity check). This can
        # help detect aliasing/mutation issues.
        action_idx = None
        for i, a in enumerate(infoset.legal_actions):
            if a is action:
                action_idx = i
                break

        # Use a shallow copy for printing to avoid later mutation changing our log
        action_copy = action.copy()
        print(f"  chosen action (id={id(action)} index_in_legal_actions={action_idx}): {cards_to_str(action_copy)}")

        # Step the environment
        obs, reward, done, _ = env.step(action)

        # Print post-action hands and played cards
        for pos in ['landlord', 'landlord_up', 'landlord_down']:
            cur_hand = env._env.info_sets[pos].player_hand_cards.copy()
            cur_hand.sort()
            print(f"  {pos} hand after action: {cards_to_str(cur_hand)}")
        # pretty-print played_cards
        pretty_played = {p: cards_to_str(c) for p, c in env._env.played_cards.items()}
        print(f"  played_cards: {pretty_played}")
        step_idx += 1

    print('Game finished. Winner:', env._game_winner)
    print('Num wins:', env._env.num_wins)
    print('Scores:', env._env.num_scores)


if __name__ == '__main__':
    main()
