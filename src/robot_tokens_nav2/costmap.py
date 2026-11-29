"""Add token cost to occupancy / costmap cells for a planned travel distance."""

from __future__ import annotations

from decimal import Decimal
from typing import Optional, Sequence

from robot_tokens import PriceList, Wallet
from robot_tokens.amount import AmountLike, format_amount, to_non_negative

MAX_CELL_COST = 255


class TokenCostLayer:
    """A costmap-layer concept that turns path distance into token and cell costs.

    This is not a compiled Nav2 plugin. It implements the arithmetic a plugin
    would use so CI can test it without ROS 2 or Nav2.
    """

    def __init__(
        self,
        *,
        tokens_per_meter: Optional[AmountLike] = None,
        prices: Optional[PriceList] = None,
        good: str = "motion",
        cell_size_m: AmountLike = "0.05",
        tokens_per_cost: AmountLike = 1,
        max_cost: int = MAX_CELL_COST,
        wallet: Optional[Wallet] = None,
    ) -> None:
        if prices is not None:
            catalog = prices
        elif wallet is not None:
            catalog = wallet.prices
        else:
            catalog = PriceList.default()
        if tokens_per_meter is None:
            rate = catalog.get(good).tokens_per_unit
        else:
            rate = to_non_negative(tokens_per_meter, what="tokens_per_meter")
        self.prices = catalog
        self.good = good
        self.tokens_per_meter = rate
        self.cell_size_m = to_non_negative(cell_size_m, what="cell_size_m")
        self.tokens_per_cost = to_non_negative(tokens_per_cost, what="tokens_per_cost")
        self.max_cost = max_cost
        self.wallet = wallet

    def tokens_for_distance(self, meters: AmountLike) -> Decimal:
        distance = to_non_negative(meters, what="meters")
        return self.prices.get(self.good).quote(distance) if self.good in self.prices else (
            self.tokens_per_meter * distance
        )

    def tokens_for_cells(self, cell_count: int) -> Decimal:
        if cell_count < 0:
            raise ValueError("cell_count must be >= 0")
        meters = self.cell_size_m * cell_count
        return self.tokens_for_distance(meters)

    def inflate_cell(self, base_cost: int, added_tokens: AmountLike) -> int:
        """Add token cost to a cell and clamp to ``max_cost`` (default 255)."""
        if base_cost < 0:
            raise ValueError("base_cost must be >= 0")
        tokens = to_non_negative(added_tokens, what="added_tokens")
        if self.tokens_per_cost == 0:
            added = 0
        else:
            added = int((tokens / self.tokens_per_cost).to_integral_value(rounding="ROUND_UP"))
        value = base_cost + added
        if value > self.max_cost:
            return self.max_cost
        return value

    def inflate_row(self, base_costs: Sequence[int], added_tokens: AmountLike) -> list[int]:
        return [self.inflate_cell(base, added_tokens) for base in base_costs]

    def affordable_distance(self) -> Optional[Decimal]:
        """Meters the wallet can still afford at this layer's motion price."""
        if self.wallet is None or self.tokens_per_meter == 0:
            return None
        remaining = self.wallet.remaining_budget()
        return remaining / self.tokens_per_meter

    def describe(self) -> str:
        return (
            f"TokenCostLayer good={self.good} "
            f"tokens_per_meter={format_amount(self.tokens_per_meter)} "
            f"cell_size_m={format_amount(self.cell_size_m)}"
        )
