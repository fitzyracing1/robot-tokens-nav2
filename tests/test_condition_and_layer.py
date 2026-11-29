from decimal import Decimal

import pytest
from robot_tokens import Wallet

from robot_tokens_nav2 import FAILURE, SUCCESS, TokenCostLayer, TokensAffordable


def test_condition_success_and_failure():
    wallet = Wallet(balance=10)
    node = TokensAffordable(wallet, "motion", 4)  # 8 tokens
    assert node.tick() == SUCCESS
    assert node.cost() == Decimal(8)
    wallet.spend("motion", 4)
    assert node.tick() == FAILURE
    node.halt()  # should not raise


def test_cost_layer_tokens_and_inflation():
    layer = TokenCostLayer(cell_size_m="0.05", tokens_per_cost=1)
    # default motion is 2 tokens/m; 10 cells * 0.05 m = 0.5 m = 1 token
    assert layer.tokens_for_cells(10) == Decimal(1)
    assert layer.tokens_for_distance(3) == Decimal(6)
    assert layer.inflate_cell(10, 2) == 12
    assert layer.inflate_cell(250, 20) == 255
    assert layer.inflate_row([1, 2, 3], 2) == [3, 4, 5]


def test_affordable_distance_from_wallet():
    wallet = Wallet(balance=10, cap=8)
    layer = TokenCostLayer(wallet=wallet)
    # remaining budget 8 tokens / 2 tokens per meter = 4 m
    assert layer.affordable_distance() == Decimal(4)
    with pytest.raises(ValueError):
        layer.tokens_for_cells(-1)
