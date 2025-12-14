# Arquitectura del Paquete

## Diagrama de Módulos

```
┌─────────────────────────────────────────────────────────────┐
│                     Usuario / Aplicación                      │
└───────────────────────────┬─────────────────────────────────┘
                            │
                    ┌───────┴───────┐
                    │  quick_buy()  │
                    │  quick_sell() │
                    └───────┬───────┘
                            │
        ┌───────────────────┴───────────────────┐
        │                                       │
┌───────▼────────────────────────────────┐     │
│   HeliusTransactionBuilder             │     │
│   ─────────────────────────            │     │
│   + from_private_key()                 │     │
│   + buy_token()                        │     │
│   + sell_token()                       │     │
│   + build_swap_transaction()           │     │
│   + build_sell_transaction()           │     │
│   + sign_transaction()                 │     │
│   + send_transaction()                 │     │
│   + confirm_transaction()              │     │
└────┬──────────┬──────────┬─────────┬──┘     │
     │          │          │         │        │
     │          │          │         │        │
┌────▼────┐ ┌──▼──────┐ ┌─▼──────┐ ┌▼────────▼─┐
│  Swap   │ │ Jupiter │ │ Signer │ │  Sender   │
│ Params  │ │ Client  │ │        │ │           │
├─────────┤ ├─────────┤ ├────────┤ ├───────────┤
│• for_   │ │• get_   │ │• sign_ │ │• send_    │
│  buy()  │ │  quote()│ │  trans │ │  trans    │
│         │ │         │ │  action│ │  action() │
│• for_   │ │• build_ │ │  ()    │ │           │
│  sell() │ │  swap_  │ │        │ │• confirm_ │
│         │ │  trans  │ │        │ │  trans    │
│         │ │  action │ │        │ │  action() │
│         │ │  ()     │ │        │ │           │
│         │ │         │ │        │ │• send_and_│
│         │ │• get_   │ │        │ │  confirm()│
│         │ │  swap_  │ │        │ │           │
│         │ │  trans  │ │        │ │           │
│         │ │  action │ │        │ │           │
│         │ │  ()     │ │        │ │           │
└─────────┘ └─────────┘ └────────┘ └───────────┘
     │           │           │           │
     └───────────┴───────────┴───────────┘
                     │
          ┌──────────┴──────────┐
          │                     │
     ┌────▼─────┐        ┌─────▼─────┐
     │ Jupiter  │        │  Solana   │
     │   API    │        │    RPC    │
     │          │        │ (Helius)  │
     └──────────┘        └───────────┘
```

## Flujo de una Operación de Compra

```
1. Usuario llama quick_buy()
          │
2. Crea HeliusTransactionBuilder
          │
3. Llama buy_token()
          │
4. Crea SwapParams.for_buy()
          │
5. JupiterClient.get_swap_transaction()
   ├─> get_quote() → Jupiter API
   └─> build_swap_transaction() → Jupiter API
          │
6. TransactionSigner.sign_transaction()
          │
7. TransactionSender.send_and_confirm()
   ├─> send_transaction() → Helius RPC
   └─> confirm_transaction() → Helius RPC
          │
8. Retorna signature
```

## Flujo de una Operación de Venta

```
1. Usuario llama quick_sell()
          │
2. Crea HeliusTransactionBuilder
          │
3. Llama sell_token()
          │
4. Crea SwapParams.for_sell()
          │
5. JupiterClient.get_swap_transaction()
   ├─> get_quote() → Jupiter API
   └─> build_swap_transaction() → Jupiter API
          │
6. TransactionSigner.sign_transaction()
          │
7. TransactionSender.send_and_confirm()
   ├─> send_transaction() → Helius RPC
   └─> confirm_transaction() → Helius RPC
          │
8. Retorna signature
```

## Diferencias Clave entre Compra y Venta

| Aspecto | Compra (BUY) | Venta (SELL) |
|---------|--------------|--------------|
| Input Mint | SOL | Token |
| Output Mint | Token | SOL |
| Amount | Lamports (SOL) | Unidades base del token |
| SwapParams | `for_buy()` | `for_sell()` |
| **Resto del flujo** | **IDÉNTICO** | **IDÉNTICO** |

## Responsabilidades de Cada Módulo

### `swap.py`
- Define estructuras de datos para swaps
- Factory methods para crear parámetros de compra/venta
- Lógica común entre buy y sell

### `jupiter.py`
- Comunicación con Jupiter API
- Obtención de quotes
- Construcción de transacciones de swap
- Sin estado, métodos estáticos

### `signer.py`
- Firma de transacciones con keypair
- Validación de firmantes
- Lógica según Jupiter DevRel

### `sender.py`
- Envío de transacciones al RPC
- Confirmación de transacciones
- Manejo de reintentos
- Configuración de commitment levels

### `transaction.py`
- Clase principal de alto nivel
- Orquesta los otros módulos
- Mantiene estado (keypair, cliente RPC)
- API pública para usuarios

### `constants.py`
- Configuración centralizada
- URLs de APIs
- Parámetros por defecto
- Direcciones de mints

## Beneficios de Esta Arquitectura

1. **Single Responsibility Principle**: Cada módulo tiene una única responsabilidad
2. **DRY (Don't Repeat Yourself)**: Código común compartido entre buy y sell
3. **Open/Closed Principle**: Fácil agregar nuevos DEX sin modificar código existente
4. **Testabilidad**: Cada módulo se puede testear independientemente
5. **Mantenibilidad**: Cambios localizados en módulos específicos
6. **Escalabilidad**: Fácil agregar nuevas funcionalidades
