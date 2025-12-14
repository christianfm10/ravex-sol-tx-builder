"""
Módulo para enviar y confirmar transacciones en Solana.
"""

import logging
from typing import Optional
from solders.transaction import VersionedTransaction  # type: ignore
from solana.rpc.async_api import AsyncClient
from solana.rpc.types import TxOpts
from solana.rpc.commitment import Confirmed, Commitment
from solders.signature import Signature  # type: ignore

logger = logging.getLogger(__name__)


class TransactionSender:
    """Manejador para enviar y confirmar transacciones."""

    def __init__(self, client: AsyncClient):
        """
        Inicializa el sender con un cliente RPC.

        Args:
            client: Cliente RPC de Solana
        """
        self.client = client

    async def send_transaction(
        self,
        transaction: VersionedTransaction,
        max_retries: int = 3,
        skip_preflight: bool = False,
    ) -> Optional[str]:
        """
        Envía una transacción firmada al RPC.

        Args:
            transaction: Transacción firmada
            max_retries: Número máximo de reintentos
            skip_preflight: Si True, omite la simulación preflight

        Returns:
            str: Signature de la transacción si fue exitosa
        """
        try:
            # Configurar opciones de transacción
            opts = TxOpts(
                skip_preflight=skip_preflight,
                preflight_commitment=Confirmed,
                max_retries=max_retries,
            )

            # Enviar transacción
            response = await self.client.send_transaction(
                transaction,
                opts=opts,
            )

            if response.value:
                signature = str(response.value)
                logger.info(f"✅ Transacción enviada: {signature}")
                return signature
            else:
                logger.error(f"Error enviando transacción: {response}")
                return None

        except Exception as e:
            logger.exception(f"Excepción enviando transacción: {e}")
            return None

    async def confirm_transaction(
        self,
        signature: str,
        commitment: Commitment = Confirmed,
    ) -> bool:
        """
        Espera la confirmación de una transacción.

        Args:
            signature: Signature de la transacción
            commitment: Nivel de compromiso deseado

        Returns:
            bool: True si la transacción fue confirmada
        """
        try:
            sig = Signature.from_string(signature)
            response = await self.client.confirm_transaction(sig, commitment)

            if response.value:
                logger.info(f"✅ Transacción confirmada: {signature}")
                return True
            else:
                logger.warning(f"Transacción aún no confirmada: {signature}")
                return False

        except Exception as e:
            logger.error(f"Error confirmando transacción: {e}")
            return False

    async def send_and_confirm(
        self,
        transaction: VersionedTransaction,
        max_retries: int = 3,
        skip_preflight: bool = False,
        wait_for_confirmation: bool = True,
    ) -> Optional[str]:
        """
        Envía una transacción y opcionalmente espera su confirmación.

        Args:
            transaction: Transacción firmada
            max_retries: Número máximo de reintentos
            skip_preflight: Si True, omite la simulación preflight
            wait_for_confirmation: Si True, espera la confirmación

        Returns:
            str: Signature de la transacción si fue exitosa
        """
        # Enviar transacción
        signature = await self.send_transaction(
            transaction,
            max_retries=max_retries,
            skip_preflight=skip_preflight,
        )

        if not signature:
            return None

        # Esperar confirmación si se solicita
        if wait_for_confirmation:
            logger.info("⏳ Esperando confirmación...")
            confirmed = await self.confirm_transaction(signature)
            if not confirmed:
                logger.warning(
                    f"Transacción enviada pero no confirmada aún: {signature}"
                )

        return signature
