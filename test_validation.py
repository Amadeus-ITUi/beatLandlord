#!/usr/bin/env python
"""Test card validation logic."""

import sys
import os
project_root = os.path.abspath(os.path.dirname(__file__))
sys.path.insert(0, project_root)

from douzero.evaluation.human_agent import str_to_cards, cards_to_str
from douzero.env import move_detector as md
from douzero.env.utils import TYPE_15_WRONG, TYPE_6_3_1
from examples.run_interactive_game import get_move_type_name

# Test case: 三带一
test_input = '4 4 4 8'
print(f"测试输入: {test_input}")

action = str_to_cards(test_input.split())
action.sort()
print(f"解析后的牌: {action}")

move_type = md.get_move_type(action)
print(f"牌型信息: {move_type}")

is_valid = move_type['type'] != TYPE_15_WRONG
print(f"是否合法: {is_valid}")

is_three_one = move_type['type'] == TYPE_6_3_1
print(f"是否三带一: {is_three_one}")

type_name = get_move_type_name(move_type['type'])
print(f"牌型名称: {type_name}")

# More tests
print("\n" + "="*50)
print("测试更多牌型:")
test_cases = [
    ('3 3', '对子'),
    ('5 5 5', '三张'),
    ('10 10 10 4', '三带一'),
    ('K K K 4 4', '三带二'),  # 三张K + 一对4
    ('3 4 5 6 7', '顺子'),
    ('3 3 4 4 5 5', '连对'),
    ('7 7 7 7', '炸弹'),
    ('X D', '王炸'),
]

for cards_str, expected in test_cases:
    cards = str_to_cards(cards_str.split())
    cards.sort()
    mt = md.get_move_type(cards)
    valid = mt['type'] != TYPE_15_WRONG
    name = get_move_type_name(mt['type'])
    status = "✓" if valid else "✗"
    print(f"{status} {cards_str:20s} -> {name:10s} (期望: {expected})")
