"""A behavior-tree condition: succeed only if the wallet can afford an action."""

from __future__ import annotations

from typing import Optional

from robot_tokens import Wallet
from robot_tokens.amount import AmountLike
from robot_tokens.prices import PriceList

SUCCESS = "SUCCESS"
FAILURE = "FAILURE"


class TokensAffordable:
    """Nav2-style BT condition node, tested without a BehaviorTree.CPP runtime.

    ``tick`` returns ``SUCCESS`` if the wallet can afford ``good`` x ``quantity``,
    otherwise ``FAILURE``. ``halt`` is a no-op so it can sit in a BT-like tree.
    """

    def __init__(
        self,
        wallet: Wallet,
        good: str,
        quantity: AmountLike = 1,
        *,
        prices: Optional[PriceList] = None,
        name: str = "TokensAffordable",
    ) -> None:
        self.wallet = wallet
        self.good = good
        self.quantity = quantity
        self.prices = prices
        self.name = name

    def tick(self) -> str:
        if self.wallet.can_afford(self.good, self.quantity, prices=self.prices):
            return SUCCESS
        return FAILURE

    def halt(self) -> None:
        return None

    def cost(self):
        return self.wallet.quote(self.good, self.quantity, prices=self.prices)
