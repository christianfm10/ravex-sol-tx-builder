"""
Cliente para interactuar con la API de Jupiter.
Maneja obtención de quotes y construcción de transacciones.
"""

import os
import base64
import logging
import httpx
from typing import Optional, Dict, Any
from solders.transaction import VersionedTransaction  # type: ignore
from dotenv import load_dotenv

from .swap import SwapParams

logger = logging.getLogger(__name__)
load_dotenv()

API_KEY = os.getenv("JUPITER_API_KEY", "your-api-key-here")


class JupiterClient:
    """Cliente para la API de Jupiter."""

    # API endpoints
    QUOTE_URL = "https://api.jup.ag/swap/v1/quote"
    SWAP_URL = "https://api.jup.ag/swap/v1/swap"
    API_KEY = API_KEY

    @classmethod
    async def get_quote(cls, params: SwapParams) -> Optional[Dict[str, Any]]:
        """
        Obtiene una cotización de Jupiter para el swap.

        Args:
            params: Parámetros del swap

        Returns:
            Dict con la respuesta del quote o None si falla
        """
        quote_url = (
            f"{cls.QUOTE_URL}"
            f"?inputMint={params.input_mint}"
            f"&outputMint={params.output_mint}"
            f"&amount={params.amount}"
            f"&slippageBps={params.slippage_bps}"
        )

        try:
            async with httpx.AsyncClient() as session:
                response = await session.get(
                    quote_url,
                    headers={"x-api-key": cls.API_KEY},
                )

                if response.status_code != 200:
                    logger.error(f"Error obteniendo quote: {response.text}")
                    return None

                quote = response.json()
                logger.debug(f"Quote obtenido: {quote}")
                return quote

        except Exception as e:
            logger.exception(f"Error obteniendo quote de Jupiter: {e}")
            return None

    @classmethod
    async def build_swap_transaction(
        cls,
        params: SwapParams,
        quote: Dict[str, Any],
    ) -> Optional[VersionedTransaction]:
        """
        Construye una transacción de swap usando Jupiter.

        Args:
            params: Parámetros del swap
            quote: Quote obtenido previamente

        Returns:
            VersionedTransaction o None si falla
        """
        swap_payload = {
            "quoteResponse": quote,
            "userPublicKey": params.user_public_key,
            "wrapAndUnwrapSol": True,
            "dynamicComputeUnitLimit": True,
            "prioritizationFeeLamports": "auto",
        }

        try:
            async with httpx.AsyncClient() as session:
                response = await session.post(
                    cls.SWAP_URL,
                    json=swap_payload,
                    headers={"x-api-key": cls.API_KEY},
                )

                if response.status_code != 200:
                    logger.error(f"Error obteniendo swap transaction: {response.text}")
                    return None

                swap_response = response.json()
                logger.debug(f"Swap response obtenido: {swap_response}")

                # Deserializar la transacción
                swap_transaction_base64 = swap_response["swapTransaction"]
                transaction_bytes = base64.b64decode(swap_transaction_base64)
                transaction = VersionedTransaction.from_bytes(transaction_bytes)

                logger.info(
                    f"✅ Transacción construida con {len(transaction.signatures)} signature(s)"
                )

                return transaction

        except Exception as e:
            logger.exception(f"Error construyendo transacción de swap: {e}")
            return None

    @classmethod
    async def get_swap_transaction(
        cls,
        params: SwapParams,
    ) -> Optional[VersionedTransaction]:
        """
        Obtiene quote y construye transacción en un solo paso.

        Args:
            params: Parámetros del swap

        Returns:
            VersionedTransaction o None si falla
        """
        # 1. Obtener quote
        quote = await cls.get_quote(params)
        if not quote:
            return None

        # 2. Construir transacción
        transaction = await cls.build_swap_transaction(params, quote)
        return transaction
