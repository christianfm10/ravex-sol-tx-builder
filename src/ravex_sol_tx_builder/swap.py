"""
Módulo base para operaciones de swap (compra/venta) de tokens.
Contiene la lógica común para construir transacciones de swap.
"""

import logging
from enum import Enum
from dataclasses import dataclass

logger = logging.getLogger(__name__)


class SwapDirection(Enum):
    """Dirección del swap."""

    BUY = "buy"  # SOL -> Token
    SELL = "sell"  # Token -> SOL


@dataclass
class SwapParams:
    """Parámetros para una operación de swap."""

    input_mint: str
    output_mint: str
    amount: int
    slippage_bps: int
    user_public_key: str

    @classmethod
    def for_buy(
        cls,
        token_mint: str,
        amount_in_sol: float,
        slippage_bps: int,
        user_public_key: str,
    ) -> SwapParams:
        """
        Crea parámetros para una operación de compra (SOL -> Token).

        Args:
            token_mint: Dirección del token a comprar
            amount_in_sol: Cantidad de SOL a gastar
            slippage_bps: Slippage en basis points
            user_public_key: Public key del usuario

        Returns:
            SwapParams: Parámetros configurados para compra
        """
        from .constants import SOL_MINT

        amount_lamports = int(amount_in_sol * 1_000_000_000)

        return cls(
            input_mint=SOL_MINT,
            output_mint=token_mint,
            amount=amount_lamports,
            slippage_bps=slippage_bps,
            user_public_key=user_public_key,
        )

    @classmethod
    def for_sell(
        cls,
        token_mint: str,
        amount_tokens: int,
        slippage_bps: int,
        user_public_key: str,
    ) -> SwapParams:
        """
        Crea parámetros para una operación de venta (Token -> SOL).

        Args:
            token_mint: Dirección del token a vender
            amount_tokens: Cantidad de tokens a vender (en unidades base)
            slippage_bps: Slippage en basis points
            user_public_key: Public key del usuario

        Returns:
            SwapParams: Parámetros configurados para venta
        """
        from .constants import SOL_MINT

        return cls(
            input_mint=token_mint,
            output_mint=SOL_MINT,
            amount=amount_tokens,
            slippage_bps=slippage_bps,
            user_public_key=user_public_key,
        )
