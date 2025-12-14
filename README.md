# 🚀 Ravex Solana Transaction Builder

Builder, signer y sender de transacciones en Solana usando Jupiter.

## 📦 Descripción

Este paquete facilita la compra y venta de tokens en Solana usando el agregador Jupiter y el RPC de Helius. Ofrece una API simple y clara para construir, firmar y enviar transacciones.

## ✨ Características

- 🔄 Compra y venta de tokens usando Jupiter
- 🔐 Firma local de transacciones
- 🌐 Integración con Helius RPC
- 🧩 Arquitectura modular y escalable
- 📝 Código limpio y bien documentado
- 🎯 API simple y fácil de usar

## 📋 Requisitos Previos

### 1. Instalar Dependencias

```bash
uv add solana solders base58 httpx
```

### 2. Configurar Variables de Entorno

Crea un archivo `.env` o exporta estas variables:

```bash
export HELIUS_API_KEY="tu-api-key-de-helius"
export SOLANA_PRIVATE_KEY="tu-clave-privada-en-base58"
```

#### Obtener API Key de Helius

1. Visita https://helius.dev
2. Crea una cuenta
3. Genera una API key gratuita

#### Obtener tu Clave Privada

Tu clave privada debe estar en formato base58. Si tienes un archivo JSON de Phantom/Solflare:

```python
import json
import base58

# Leer el archivo JSON de tu wallet
with open('keypair.json') as f:
    keypair = json.load(f)

# Convertir a base58
private_key = base58.b58encode(bytes(keypair)).decode()
print(private_key)
```

## 🎯 Uso Básico

### Opción 1: Función Rápida (Quick Buy/Sell)

La forma más simple de comprar o vender un token:

```python
import asyncio
from ravex_sol_tx_builder import quick_buy, quick_sell

async def main():
    # Comprar token
    buy_signature = await quick_buy(
        helius_api_key="tu-api-key",
        private_key="tu-clave-privada",
        token_mint="DezXAZ8z7PnrnRJjz3wXBoRgixCa6xjnB7YaB1pPB263",  # BONK
        amount_in_sol=0.01,  # 0.01 SOL
        slippage_bps=500,    # 5% slippage
    )

    if buy_signature:
        print(f"✅ Compra exitosa: {buy_signature}")
        print(f"Ver en: https://solscan.io/tx/{buy_signature}")
    
    # Vender token
    sell_signature = await quick_sell(
        helius_api_key="tu-api-key",
        private_key="tu-clave-privada",
        token_mint="DezXAZ8z7PnrnRJjz3wXBoRgixCa6xjnB7YaB1pPB263",  # BONK
        amount_tokens=100000000,  # Unidades base del token
        slippage_bps=500,
    )

asyncio.run(main())
```

### Opción 2: Uso con Clase (Más Control)

Para tener más control sobre cada paso:

```python
import asyncio
from ravex_sol_tx_builder import HeliusTransactionBuilder

async def main():
    # Crear el builder
    builder = HeliusTransactionBuilder.from_private_key(
        helius_api_key="tu-api-key",
        private_key="tu-clave-privada"
    )

    try:
        # Comprar token
        buy_sig = await builder.buy_token(
            token_mint="DezXAZ8z7PnrnRJjz3wXBoRgixCa6xjnB7YaB1pPB263",
            amount_in_sol=0.01,
            slippage_bps=500,
            wait_for_confirmation=True
        )

        if buy_sig:
            print(f"✅ Compra exitosa: {buy_sig}")
        
        # Vender token
        sell_sig = await builder.sell_token(
            token_mint="DezXAZ8z7PnrnRJjz3wXBoRgixCa6xjnB7YaB1pPB263",
            amount_tokens=100000000,
            slippage_bps=500,
            wait_for_confirmation=True
        )
        
        if sell_sig:
            print(f"✅ Venta exitosa: {sell_sig}")
    finally:
        await builder.close()

asyncio.run(main())
```

### Opción 3: Control Total (Paso a Paso)

Para control completo sobre construcción, firma y envío:

```python
import asyncio
from ravex_sol_tx_builder import HeliusTransactionBuilder

async def main():
    builder = HeliusTransactionBuilder.from_private_key(
        helius_api_key="tu-api-key",
        private_key="tu-clave-privada"
    )

    try:
        # 1. Construir transacción de compra
        tx = await builder.build_swap_transaction(
            token_mint="DezXAZ8z7PnrnRJjz3wXBoRgixCa6xjnB7YaB1pPB263",
            amount_in_sol=0.01,
            slippage_bps=500,
        )

        if not tx:
            print("Error construyendo transacción")
            return

        # 2. Firmar localmente
        signed_tx = builder.sign_transaction(tx)

        # 3. Enviar al RPC
        signature = await builder.send_transaction(signed_tx)

        if signature:
            # 4. Confirmar
            confirmed = await builder.confirm_transaction(signature)
            if confirmed:
                print(f"✅ Confirmado: {signature}")

    finally:
        await builder.close()

asyncio.run(main())
```

## 🔧 Parámetros Importantes

### Token Mint

La dirección del token que quieres comprar. Ejemplos:

- BONK: `DezXAZ8z7PnrnRJjz3wXBoRgixCa6xjnB7YaB1pPB263`
- WIF: `EKpQGSJtjMFqKZ9KQanSqYXRcF8fBopzLHYxdM65zcjm`

Puedes encontrar el mint address en:

- Solscan: https://solscan.io
- DexScreener: https://dexscreener.com
- Birdeye: https://birdeye.so

### Amount in SOL

La cantidad de SOL que quieres gastar (se convierte automáticamente a lamports).

### Slippage BPS

Slippage en basis points (1 bp = 0.01%):

- `100` = 1%
- `500` = 5% (recomendado)
- `1000` = 10%

Para tokens muy volátiles, usa mayor slippage.

## 📊 Características

### ✅ Lo que hace el módulo:

1. **Construir transacción**: Usa Jupiter API para obtener la mejor ruta de swap
2. **Firmar localmente**: Tu clave privada nunca sale de tu máquina
3. **Enviar al RPC**: Envía la transacción a Helius con optimizaciones
4. **Confirmar**: Espera la confirmación en blockchain (opcional)

### 🔒 Seguridad:

- Las claves privadas se manejan localmente con `solders`
- No se envían claves privadas por la red
- Compatible con hardware wallets si se adapta el código

### ⚡ Optimizaciones:

- Usa Jupiter para encontrar las mejores rutas
- Calcula automáticamente compute units y priority fees
- Wrapping/unwrapping automático de SOL

## 🛠️ Troubleshooting

### Error: "Transaction simulation failed"

- **Causa**: Slippage muy bajo, pool sin liquidez, o error en parámetros
- **Solución**: Aumenta el slippage o verifica que el token tenga liquidez

### Error: "Blockhash not found"

- **Causa**: La transacción tardó mucho en enviarse
- **Solución**: Obtén un nuevo blockhash y reintenta

### Error: "Insufficient funds"

- **Causa**: No tienes suficiente SOL en tu wallet
- **Solución**: Asegúrate de tener SOL + fees (~0.001 SOL extra para fees)

### La transacción no se confirma

- **Causa**: Network congestion o priority fee muy bajo
- **Solución**: La transacción puede confirmar eventualmente, o puedes reenviarla

## 📝 Ejemplo Completo con Manejo de Errores

```python
import asyncio
import os
from transaction import HeliusTransactionBuilder

async def comprar_con_manejo_errores():
    HELIUS_API_KEY = os.getenv("HELIUS_API_KEY")
    PRIVATE_KEY = os.getenv("SOLANA_PRIVATE_KEY")

    if not HELIUS_API_KEY or not PRIVATE_KEY:
        print("❌ Faltan variables de entorno")
        return

    builder = HeliusTransactionBuilder.from_private_key(
        HELIUS_API_KEY,
        PRIVATE_KEY
    )

    try:
        print("🔍 Iniciando compra...")

        signature = await builder.buy_token(
            token_mint="DezXAZ8z7PnrnRJjz3wXBoRgixCa6xjnB7YaB1pPB263",
            amount_in_sol=0.01,
            slippage_bps=500,
            wait_for_confirmation=True
        )

        if signature:
            print(f"\n🎉 ¡Éxito!")
            print(f"📊 Solscan: https://solscan.io/tx/{signature}")
            print(f"📊 Explorer: https://explorer.solana.com/tx/{signature}")
            return signature
        else:
            print("\n❌ La compra no se completó")
            return None

    except Exception as e:
        print(f"\n💥 Error: {e}")
        return None
    finally:
        await builder.close()

if __name__ == "__main__":
    asyncio.run(comprar_con_manejo_errores())
```

## 🔗 Enlaces Útiles

- **Helius Docs**: https://docs.helius.dev
- **Jupiter API**: https://station.jup.ag/docs/apis/swap-api
- **Solana Docs**: https://docs.solana.com
- **Solders**: https://github.com/kevinheavey/solders

## ⚠️ Advertencias

1. **Testea primero en devnet** antes de usar dinero real
2. **Verifica siempre** el token mint antes de comprar
3. **Usa slippage apropiado** para evitar fallos
4. **Ten SOL extra** para fees (~0.001-0.01 SOL)
5. **No compartas** tu clave privada nunca

---

¿Preguntas? Revisa los ejemplos en `example_buy.py` o el código fuente en `transaction.py`.
