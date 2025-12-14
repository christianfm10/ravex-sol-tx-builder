"""
Ejemplo de uso del módulo transaction.py para comprar y vender memecoins
usando el RPC de Helius.
"""

import asyncio
import os
import logging
from ravex_sol_tx_builder.transaction import (
    HeliusTransactionBuilder,
    quick_buy,
    quick_sell,
)
from dotenv import load_dotenv

load_dotenv()

# Configurar logging
logging.basicConfig(
    level=logging.INFO, format="%(asctime)s - %(name)s - %(levelname)s - %(message)s"
)

logging.getLogger("httpx").setLevel(logging.WARNING)
logger = logging.getLogger("BuySellExample")


async def ejemplo_compra_basica():
    """Ejemplo básico de compra de un token."""

    # Configuración (usa variables de entorno o valores directos)
    HELIUS_API_KEY = os.getenv("HELIUS_API_KEY", "tu-api-key-aqui")
    PRIVATE_KEY = os.getenv("SOLANA_PRIVATE_KEY", "tu-clave-privada-base58-aqui")

    # Token a comprar (ejemplo: BONK)
    TOKEN_MINT = "DezXAZ8z7PnrnRJjz3wXBoRgixCa6xjnB7YaB1pPB263"  # BONK
    AMOUNT_SOL = 0.001  # Cantidad en SOL a gastar

    logger.info("=== Ejemplo de Compra Básica ===\n")

    # Usar la función quick_buy para una compra rápida
    signature = await quick_buy(
        helius_api_key=HELIUS_API_KEY,
        private_key=PRIVATE_KEY,
        token_mint=TOKEN_MINT,
        amount_in_sol=AMOUNT_SOL,
        slippage_bps=500,  # 5% slippage
    )

    if signature:
        logger.info("\n✅ Compra completada exitosamente!")
        logger.info(f"🔗 Solscan: https://solscan.io/tx/{signature}")
        logger.info(f"🔗 Solana Explorer: https://explorer.solana.com/tx/{signature}")
    else:
        logger.error("\n❌ La compra falló")


async def ejemplo_venta_basica():
    """Ejemplo básico de venta de un token."""

    # Configuración
    HELIUS_API_KEY = os.getenv("HELIUS_API_KEY", "tu-api-key-aqui")

    PRIVATE_KEY = os.getenv("SOLANA_PRIVATE_KEY", "tu-clave-privada-base58-aqui")

    # Token a vender (ejemplo: BONK)
    TOKEN_MINT = "DezXAZ8z7PnrnRJjz3wXBoRgixCa6xjnB7YaB1pPB263"  # BONK
    TOKEN_MINT = "96h69Jg2zYtwY9BpuHVMaa7VPw6uyNKPRTWcNPyfpump"  # XSTREAM

    # Para vender, especifica la cantidad en unidades base del token
    # BONK tiene 5 decimales, así que para vender 1000 BONK:
    # amount = 1000 * (10 ** 5) = 100000000
    AMOUNT_TOKENS = 100_000_000_0  # 1000 BONK

    logger.info("=== Ejemplo de Venta Básica ===\n")

    # Usar la función quick_sell para una venta rápida
    signature = await quick_sell(
        helius_api_key=HELIUS_API_KEY,
        private_key=PRIVATE_KEY,
        token_mint=TOKEN_MINT,
        amount_tokens=AMOUNT_TOKENS,
        slippage_bps=500,  # 5% slippage
    )

    if signature:
        logger.info("\n✅ Venta completada exitosamente!")
        logger.info(f"🔗 Solscan: https://solscan.io/tx/{signature}")
        logger.info(f"🔗 Solana Explorer: https://explorer.solana.com/tx/{signature}")
    else:
        logger.error("\n❌ La venta falló")


async def ejemplo_compra_venta_avanzado():
    """Ejemplo avanzado con más control sobre el proceso."""

    # Configuración
    HELIUS_API_KEY = os.getenv("HELIUS_API_KEY", "tu-api-key-aqui")
    PRIVATE_KEY = os.getenv("SOLANA_PRIVATE_KEY", "tu-clave-privada-base58-aqui")

    # Token
    TOKEN_MINT = "DezXAZ8z7PnrnRJjz3wXBoRgixCa6xjnB7YaB1pPB263"  # BONK
    AMOUNT_SOL = 0.001

    logger.info("=== Ejemplo Avanzado: Compra y Venta ===\n")

    # Crear instancia del builder
    builder = HeliusTransactionBuilder.from_private_key(HELIUS_API_KEY, PRIVATE_KEY)

    try:
        # PASO 1: COMPRAR
        logger.info("🔨 COMPRANDO...")
        buy_signature = await builder.buy_token(
            token_mint=TOKEN_MINT,
            amount_in_sol=AMOUNT_SOL,
            slippage_bps=300,  # 3% slippage
            wait_for_confirmation=True,
        )

        if not buy_signature:
            logger.error("❌ Error en la compra")
            return

        logger.info(f"✅ Compra exitosa: {buy_signature}")

        # PASO 2: VENDER (después de confirmar la compra)
        logger.info("\n🔨 VENDIENDO...")

        # Asumiendo que compramos tokens, ahora los vendemos todos
        # Necesitarías consultar tu balance para saber cuántos tokens tienes
        AMOUNT_TO_SELL = 100000000  # Ajustar según tu balance

        sell_signature = await builder.sell_token(
            token_mint=TOKEN_MINT,
            amount_tokens=AMOUNT_TO_SELL,
            slippage_bps=300,
            wait_for_confirmation=True,
        )

        if sell_signature:
            logger.info(f"✅ Venta exitosa: {sell_signature}")
            logger.info("\n🎉 Ciclo completo de compra/venta exitoso!")
        else:
            logger.error("❌ Error en la venta")

    finally:
        # Cerrar el cliente
        await builder.close()


async def main():
    """Función principal que ejecuta los ejemplos."""

    # Descomentar el ejemplo que quieras ejecutar:

    # Ejemplo 1: Compra básica
    # await ejemplo_compra_basica()

    # Ejemplo 2: Venta básica
    await ejemplo_venta_basica()

    # Ejemplo 3: Compra y venta avanzado
    # await ejemplo_compra_venta_avanzado()


if __name__ == "__main__":
    # Ejecutar el ejemplo
    asyncio.run(main())
