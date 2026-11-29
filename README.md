# robot-tokens-nav2

A [robot-tokens](https://github.com/fitzyracing1/robot-tokens) adapter for
Nav2. It adds a **behavior-tree condition** (`TokensAffordable`) and a
**token costmap layer** that turns travel distance into token and cell costs.

This is an unofficial adapter. It is not part of Nav2 or ROS 2, and nothing
here is submitted to those projects.

Python tests run without Nav2 or ROS. A header-only C++ helper
(`include/robot_tokens_nav2/token_cost.hpp`) is compiled with `g++` in CI,
also without Nav2 headers, so the same arithmetic can be dropped into a
real plugin later.

## Install

```bash
pip install git+https://github.com/fitzyracing1/robot-tokens-nav2.git@feat/initial
```

Until the implementation PR is merged, install from the `feat/initial` branch
as shown. Depends on [robot-tokens](https://github.com/fitzyracing1/robot-tokens).

## Usage

```python
from robot_tokens import Wallet
from robot_tokens_nav2 import FAILURE, SUCCESS, TokenCostLayer, TokensAffordable

wallet = Wallet(balance=20, cap=16)
condition = TokensAffordable(wallet, "motion", 3)  # 6 tokens
assert condition.tick() == SUCCESS

layer = TokenCostLayer(wallet=wallet, cell_size_m="0.05")
print(layer.tokens_for_distance(3))
print(layer.affordable_distance())
print(layer.inflate_cell(10, 2))
```

## License

MIT. Copyright (c) 2026 Joshua Almeida
