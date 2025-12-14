"""
Módulo principal para construir, firmar y enviar transacciones de compra/venta
de tokens usando Jupiter en Solana con el RPC de Helius.
"""

import base58
import logging
from typing import Optional

from solders.keypair import Keypair  # type: ignore
from solders.transaction import VersionedTransaction  # type: ignore
from solana.rpc.async_api import AsyncClient

from .swap import SwapParams
from .jupiter import JupiterClient
from .signer import TransactionSigner
from .sender import TransactionSender

# Configurar logging
logger = logging.getLogger(__name__)
logging.basicConfig(
    level=logging.INFO, format="%(asctime)s - %(name)s - %(levelname)s - %(message)s"
)


class HeliusTransactionBuilder:
    """
    Clase principal para construir, firmar y enviar transacciones de tokens
    en Solana usando Jupiter y el RPC de Helius.
    """

    def __init__(self, helius_api_key: str, keypair: Keypair):
        """
        Inicializa el constructor de transacciones.

        Args:
            helius_api_key: API key de Helius
            keypair: Keypair de Solana para firmar transacciones
        """
        self.helius_rpc_url = (
            f"https://mainnet.helius-rpc.com/?api-key={helius_api_key}"
        )
        self.keypair = keypair
        self.client = AsyncClient(self.helius_rpc_url)
        self.sender = TransactionSender(self.client)

    @classmethod
    def from_private_key(cls, helius_api_key: str, private_key: str):
        """
        Crea una instancia desde una clave privada en formato base58.

        Args:
            helius_api_key: API key de Helius
            private_key: Clave privada en formato base58

        Returns:
            HeliusTransactionBuilder: Instancia configurada
        """
        private_key_bytes = base58.b58decode(private_key)
        keypair = Keypair.from_bytes(private_key_bytes)
        return cls(helius_api_key, keypair)

    async def build_swap_transaction(
        self,
        token_mint: str,
        amount_in_sol: float,
        slippage_bps: int = 500,
    ) -> Optional[VersionedTransaction]:
        """
        Construye una transacción para comprar un token usando Jupiter.

        Args:
            token_mint: Dirección del token a comprar
            amount_in_sol: Cantidad de SOL a gastar
            slippage_bps: Slippage en basis points (500 = 5%)

        Returns:
            VersionedTransaction: Transacción construida pero sin firmar
        """
        params = SwapParams.for_buy(
            token_mint=token_mint,
            amount_in_sol=amount_in_sol,
            slippage_bps=slippage_bps,
            user_public_key=str(self.keypair.pubkey()),
        )

        return await JupiterClient.get_swap_transaction(params)

    async def build_sell_transaction(
        self,
        token_mint: str,
        amount_tokens: int,
        slippage_bps: int = 500,
    ) -> Optional[VersionedTransaction]:
        """
        Construye una transacción para vender un token a SOL usando Jupiter.

        Args:
            token_mint: Dirección del token a vender
            amount_tokens: Cantidad de tokens a vender (en unidades base del token)
            slippage_bps: Slippage en basis points (500 = 5%)

        Returns:
            VersionedTransaction: Transacción construida pero sin firmar
        """
        params = SwapParams.for_sell(
            token_mint=token_mint,
            amount_tokens=amount_tokens,
            slippage_bps=slippage_bps,
            user_public_key=str(self.keypair.pubkey()),
        )

        return await JupiterClient.get_swap_transaction(params)

    def sign_transaction(
        self, transaction: VersionedTransaction
    ) -> VersionedTransaction:
        """
        Firma una transacción localmente con el keypair.

        Args:
            transaction: Transacción que necesita ser firmada

        Returns:
            VersionedTransaction: Transacción correctamente firmada
        """
        return TransactionSigner.sign_transaction(transaction, self.keypair)

    async def send_transaction(
        self,
        transaction: VersionedTransaction,
        max_retries: int = 3,
        skip_preflight: bool = False,
    ) -> Optional[str]:
        """
        Envía una transacción firmada al RPC de Helius.

        Args:
            transaction: Transacción firmada
            max_retries: Número máximo de reintentos
            skip_preflight: Si True, omite la simulación preflight

        Returns:
            str: Signature de la transacción si fue exitosa
        """
        return await self.sender.send_transaction(
            transaction, max_retries, skip_preflight
        )

    async def confirm_transaction(
        self,
        signature: str,
    ) -> bool:
        """
        Espera la confirmación de una transacción.

        Args:
            signature: Signature de la transacción

        Returns:
            bool: True si la transacción fue confirmada
        """
        return await self.sender.confirm_transaction(signature)

    async def buy_token(
        self,
        token_mint: str,
        amount_in_sol: float,
        slippage_bps: int = 500,
        wait_for_confirmation: bool = True,
    ) -> Optional[str]:
        """
        Función completa para comprar un token: construir, firmar y enviar.

        Args:
            token_mint: Dirección del token a comprar
            amount_in_sol: Cantidad de SOL a gastar
            slippage_bps: Slippage en basis points (500 = 5%)
            wait_for_confirmation: Si True, espera la confirmación

        Returns:
            str: Signature de la transacción si fue exitosa
        """
        logger.info(f"🔨 Construyendo transacción para comprar {token_mint}...")

        # 1. Construir la transacción
        transaction = await self.build_swap_transaction(
            token_mint=token_mint,
            amount_in_sol=amount_in_sol,
            slippage_bps=slippage_bps,
        )

        if not transaction:
            logger.error("No se pudo construir la transacción")
            return None

        logger.info("✍️  Firmando transacción localmente...")

        # 2. Firmar la transacción
        signed_transaction = self.sign_transaction(transaction)

        logger.info("📤 Enviando transacción al RPC de Helius...")

        # 3. Enviar y opcionalmente confirmar
        signature = await self.sender.send_and_confirm(
            signed_transaction,
            wait_for_confirmation=wait_for_confirmation,
        )

        if signature and wait_for_confirmation:
            logger.info(f"🎉 Compra exitosa! Signature: {signature}")

        return signature

    async def sell_token(
        self,
        token_mint: str,
        amount_tokens: int,
        slippage_bps: int = 500,
        wait_for_confirmation: bool = True,
    ) -> Optional[str]:
        """
        Función completa para vender un token: construir, firmar y enviar.

        Args:
            token_mint: Dirección del token a vender
            amount_tokens: Cantidad de tokens a vender (en unidades base del token)
            slippage_bps: Slippage en basis points (500 = 5%)
            wait_for_confirmation: Si True, espera la confirmación

        Returns:
            str: Signature de la transacción si fue exitosa
        """
        logger.info(f"🔨 Construyendo transacción para vender {token_mint}...")

        # 1. Construir la transacción
        transaction = await self.build_sell_transaction(
            token_mint=token_mint,
            amount_tokens=amount_tokens,
            slippage_bps=slippage_bps,
        )

        if not transaction:
            logger.error("No se pudo construir la transacción de venta")
            return None

        logger.info("✍️  Firmando transacción localmente...")

        # 2. Firmar la transacción
        signed_transaction = self.sign_transaction(transaction)

        logger.info("📤 Enviando transacción al RPC de Helius...")

        # 3. Enviar y opcionalmente confirmar
        signature = await self.sender.send_and_confirm(
            signed_transaction,
            wait_for_confirmation=wait_for_confirmation,
        )

        if signature and wait_for_confirmation:
            logger.info(f"🎉 Venta exitosa! Signature: {signature}")

        return signature

    async def close(self):
        """Cierra el cliente RPC."""
        await self.client.close()


# Funciones de utilidad para uso rápido
async def quick_buy(
    helius_api_key: str,
    private_key: str,
    token_mint: str,
    amount_in_sol: float,
    slippage_bps: int = 500,
) -> Optional[str]:
    """
    Función de utilidad para comprar un token rápidamente.

    Args:
        helius_api_key: API key de Helius
        private_key: Clave privada en formato base58
        token_mint: Dirección del token a comprar
        amount_in_sol: Cantidad de SOL a gastar
        slippage_bps: Slippage en basis points (500 = 5%)

    Returns:
        str: Signature de la transacción si fue exitosa
    """
    builder = HeliusTransactionBuilder.from_private_key(helius_api_key, private_key)

    try:
        signature = await builder.buy_token(
            token_mint=token_mint,
            amount_in_sol=amount_in_sol,
            slippage_bps=slippage_bps,
        )
        return signature
    finally:
        await builder.close()


async def quick_sell(
    helius_api_key: str,
    private_key: str,
    token_mint: str,
    amount_tokens: int,
    slippage_bps: int = 500,
) -> Optional[str]:
    """
    Función de utilidad para vender un token rápidamente.

    Args:
        helius_api_key: API key de Helius
        private_key: Clave privada en formato base58
        token_mint: Dirección del token a vender
        amount_tokens: Cantidad de tokens a vender (en unidades base del token)
        slippage_bps: Slippage en basis points (500 = 5%)

    Returns:
        str: Signature de la transacción si fue exitosa
    """
    builder = HeliusTransactionBuilder.from_private_key(helius_api_key, private_key)

    try:
        signature = await builder.sell_token(
            token_mint=token_mint,
            amount_tokens=amount_tokens,
            slippage_bps=slippage_bps,
        )
        return signature
    finally:
        await builder.close()
