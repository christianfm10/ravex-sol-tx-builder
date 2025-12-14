"""Constantes y configuración del paquete."""

# Helius RPC Configuration
HELIUS_RPC_MAINNET = "https://mainnet.helius-rpc.com"
HELIUS_RPC_DEVNET = "https://devnet.helius-rpc.com"

# Jupiter API Configuration
JUPITER_QUOTE_API_V1 = "https://api.jup.ag/swap/v1/quote"
JUPITER_SWAP_API_V1 = "https://api.jup.ag/swap/v1/swap"
JUPITER_PRICE_API = "https://price.jup.ag/v4"

# Solana native addresses
SOL_MINT = "So11111111111111111111111111111111111111112"
WSOL_MINT = "So11111111111111111111111111111111111111112"

# Default transaction parameters
DEFAULT_SLIPPAGE_BPS = 500  # 5%
DEFAULT_PRIORITY_FEE = 100_000  # 0.0001 SOL
DEFAULT_COMPUTE_UNIT_LIMIT = 200_000

# Lamports per SOL
LAMPORTS_PER_SOL = 1_000_000_000
