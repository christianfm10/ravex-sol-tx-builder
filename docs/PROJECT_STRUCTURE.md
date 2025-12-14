# 📦 Ravex Solana Transaction Builder - Estructura del Proyecto

## 📁 Estructura de Archivos

```
ravex-sol-tx-builder/
├── README.md                    # Documentación principal
├── REFACTORING.md              # Resumen de cambios de refactorización
├── ARCHITECTURE.md             # Diagramas de arquitectura
├── COMPARISON.md               # Comparación antes/después
├── pyproject.toml              # Configuración del proyecto
├── examples/
│   └── buy_sell.py            # Ejemplos de uso
└── src/
    └── ravex_sol_tx_builder/
        ├── __init__.py        # Exports públicos
        ├── constants.py       # Constantes y configuración
        ├── swap.py           # Lógica base de swap (NUEVO)
        ├── jupiter.py        # Cliente Jupiter API (NUEVO)
        ├── signer.py         # Firma de transacciones (NUEVO)
        ├── sender.py         # Envío de transacciones (NUEVO)
        └── transaction.py    # Builder principal (REFACTORIZADO)
```

## 🎯 Módulos Principales

### 1. `constants.py`
Configuración centralizada del proyecto.

**Exports:**
- `SOL_MINT`: Dirección del mint de SOL
- `JUPITER_QUOTE_API_V1`: URL de la API de quotes
- `JUPITER_SWAP_API_V1`: URL de la API de swap
- `DEFAULT_SLIPPAGE_BPS`: Slippage por defecto (5%)
- `LAMPORTS_PER_SOL`: Constante de conversión

### 2. `swap.py` 🆕
Estructuras de datos y lógica base para swaps.

**Classes:**
- `SwapDirection`: Enum (BUY, SELL)
- `SwapParams`: Dataclass con parámetros del swap
  - `for_buy()`: Factory para compras
  - `for_sell()`: Factory para ventas

**Por qué existe:** Elimina duplicación entre buy y sell usando parámetros comunes.

### 3. `jupiter.py` 🆕
Cliente para interactuar con Jupiter API.

**Class:**
- `JupiterClient`: Cliente estático
  - `get_quote()`: Obtiene cotización
  - `build_swap_transaction()`: Construye transacción
  - `get_swap_transaction()`: Proceso completo

**Por qué existe:** Separa la lógica de Jupiter del builder principal.

### 4. `signer.py` 🆕
Manejo de firma de transacciones.

**Class:**
- `TransactionSigner`: Firmador de transacciones
  - `sign_transaction()`: Firma con keypair

**Por qué existe:** Aísla la lógica de firma que es idéntica para buy/sell.

### 5. `sender.py` 🆕
Envío y confirmación de transacciones.

**Class:**
- `TransactionSender`: Maneja comunicación con RPC
  - `send_transaction()`: Envía al RPC
  - `confirm_transaction()`: Espera confirmación
  - `send_and_confirm()`: Proceso completo

**Por qué existe:** Centraliza la comunicación con el RPC de Helius.

### 6. `transaction.py` ♻️
Clase principal que orquesta todos los módulos.

**Class:**
- `HeliusTransactionBuilder`: Builder principal
  - `from_private_key()`: Constructor desde clave privada
  - `buy_token()`: Compra de token
  - `sell_token()`: Venta de token
  - `build_swap_transaction()`: Construye TX de compra
  - `build_sell_transaction()`: Construye TX de venta
  - `sign_transaction()`: Firma TX (delega a TransactionSigner)
  - `send_transaction()`: Envía TX (delega a TransactionSender)
  - `confirm_transaction()`: Confirma TX (delega a TransactionSender)
  - `close()`: Cierra cliente RPC

**Functions:**
- `quick_buy()`: Compra rápida en una línea
- `quick_sell()`: Venta rápida en una línea

**Por qué se refactorizó:** Ahora delega responsabilidades a módulos especializados.

### 7. `__init__.py`
Punto de entrada del paquete.

**Exports públicos:**
```python
from .transaction import HeliusTransactionBuilder, quick_buy, quick_sell
from .swap import SwapParams, SwapDirection
from .jupiter import JupiterClient
from .signer import TransactionSigner
from .sender import TransactionSender
```

## 🔄 Flujo de Datos

```
Usuario
  ↓
quick_buy() / quick_sell()
  ↓
HeliusTransactionBuilder
  ├─→ SwapParams (crea parámetros)
  ├─→ JupiterClient (obtiene transacción)
  ├─→ TransactionSigner (firma)
  └─→ TransactionSender (envía y confirma)
       ↓
    Helius RPC
```

## 📚 Documentación Adicional

- **README.md**: Guía de uso y ejemplos
- **ARCHITECTURE.md**: Diagramas detallados de la arquitectura
- **REFACTORING.md**: Resumen de cambios y ventajas
- **COMPARISON.md**: Comparación código antes/después
- **examples/buy_sell.py**: Ejemplos prácticos

## 🚀 Uso Rápido

```python
from ravex_sol_tx_builder import quick_buy, quick_sell

# Comprar
signature = await quick_buy(
    helius_api_key="...",
    private_key="...",
    token_mint="...",
    amount_in_sol=0.01,
)

# Vender
signature = await quick_sell(
    helius_api_key="...",
    private_key="...",
    token_mint="...",
    amount_tokens=1000000,
)
```

## ✨ Características Clave

1. **Modular**: Cada componente tiene una responsabilidad clara
2. **DRY**: Cero duplicación de código
3. **Testeable**: Componentes aislados y testeables
4. **Escalable**: Fácil agregar nuevos DEX
5. **Mantenible**: Cambios localizados en módulos específicos
6. **Clean Code**: Código limpio y bien documentado

## 🔧 Instalación

```bash
# Instalar el paquete
uv add ravex-sol-tx-builder

# O desde el código fuente
uv sync
```

## 📦 Dependencias

- `solana`: Cliente RPC de Solana
- `solders`: Tipos y estructuras de Solana
- `base58`: Codificación de claves
- `httpx`: Cliente HTTP async

## 🎓 Próximos Pasos

1. Ver ejemplos en `examples/buy_sell.py`
2. Leer la arquitectura en `ARCHITECTURE.md`
3. Consultar comparaciones en `COMPARISON.md`
4. Empezar a construir tu aplicación!
