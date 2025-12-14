"""
Módulo para firmar transacciones localmente.
"""

import logging
from solders.keypair import Keypair  # type: ignore
from solders.transaction import VersionedTransaction  # type: ignore

logger = logging.getLogger(__name__)


class TransactionSigner:
    """Manejador para firmar transacciones."""

    @staticmethod
    def sign_transaction(
        transaction: VersionedTransaction,
        keypair: Keypair,
    ) -> VersionedTransaction:
        """
        Firma una transacción localmente con el keypair.
        Jupiter devuelve transacciones que necesitan ser firmadas por el usuario.

        Args:
            transaction: Transacción de Jupiter que puede tener firmas placeholder
            keypair: Keypair para firmar la transacción

        Returns:
            VersionedTransaction: Transacción correctamente firmada
        """
        message = transaction.message

        # Verificar cuántos firmantes se esperan
        num_required_signatures = message.header.num_required_signatures
        logger.debug(f"Firmantes requeridos según header: {num_required_signatures}")

        # Obtener las account keys del mensaje
        if hasattr(message, "account_keys"):
            account_keys = message.account_keys
            logger.debug(
                f"Primera account key (fee payer): {account_keys[0] if account_keys else 'N/A'}"
            )
            logger.debug(f"Nuestro pubkey: {keypair.pubkey()}")

            # Verificar que nuestro pubkey sea el fee payer
            if account_keys and str(account_keys[0]) != str(keypair.pubkey()):
                logger.warning("El fee payer no coincide con nuestro keypair!")
                logger.warning(f"Esperado: {account_keys[0]}")
                logger.warning(f"Nuestro: {keypair.pubkey()}")

        # MÉTODO OFICIAL de Jupiter DevRel
        # Referencia: https://github.com/Jupiter-DevRel/python-examples

        # 1. Obtener account keys y encontrar el índice del wallet
        account_keys = message.account_keys
        wallet_index = account_keys.index(keypair.pubkey())

        logger.debug(f"Índice del wallet: {wallet_index}")
        logger.debug(f"Nuestro pubkey: {keypair.pubkey()}")

        # 2. Obtener lista de firmas (placeholders)
        signers_list = list(transaction.signatures)
        logger.debug(f"Firmas placeholder: {len(signers_list)}")

        # 3. El constructor de VersionedTransaction espera una lista de Keypairs
        # Si solo necesitamos firmar con nuestro keypair (caso más común)
        signed_tx = VersionedTransaction(message, [keypair])

        logger.info("✅ Transacción firmada correctamente")

        return signed_tx
