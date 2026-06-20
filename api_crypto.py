import os
import time
import httpx
from fastapi import FastAPI, HTTPException, Query
from fastapi.middleware.cors import CORSMiddleware
from fastapi.responses import HTMLResponse

# ==========================================================================
# 1. INITIALISATION DE L'API FASTAPI
# ==========================================================================
app = FastAPI(
    title="Crypto Price API (Version Débutant)",
    description="Une API simple en un seul fichier pour récupérer le prix des cryptomonnaies.",
    version="1.0.0"
)

# ==========================================================================
# 2. CONFIGURATION DE CORS (Cross-Origin Resource Sharing)
# ==========================================================================
# Le CORS est indispensable pour que d'autres applications (comme votre site web
# local, une application mobile Flutter ou un logiciel PC) puissent envoyer des
# requêtes HTTP à cette API sans être bloquées par la sécurité du navigateur.
app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],       # Permet à n'importe quelle application de se connecter
    allow_credentials=True,
    allow_methods=["*"],       # Autorise toutes les méthodes HTTP (GET, POST, etc.)
    allow_headers=["*"],       # Autorise tous les en-têtes HTTP
)

# ==========================================================================
# 3. SYSTÈME DE CACHE EN MÉMOIRE
# ==========================================================================
# Interroger Binance à chaque seconde peut ralentir l'API et provoquer un bannissement.
# Nous utilisons un simple dictionnaire Python pour stocker temporairement les prix.
PRICE_CACHE = {}  # Format: { "BTCUSDT": { "data": {...}, "timestamp": 1690000000.0 } }
CACHE_TTL = 3     # Durée de vie du cache en secondes (ici 3 secondes)

# Client HTTP asynchrone pour interroger Binance de manière efficace
client = httpx.AsyncClient()

# Liste des cryptomonnaies populaires affichées par défaut sur notre Dashboard
POPULAR_CRYPTOS = [
    {"symbol": "BTCUSDT", "name": "Bitcoin", "icon": "BTC"},
    {"symbol": "ETHUSDT", "name": "Ethereum", "icon": "ETH"},
    {"symbol": "BNBUSDT", "name": "BNB", "icon": "BNB"},
    {"symbol": "SOLUSDT", "name": "Solana", "icon": "SOL"},
    {"symbol": "ADAUSDT", "name": "Cardano", "icon": "ADA"},
    {"symbol": "XRPUSDT", "name": "Ripple", "icon": "XRP"},
    {"symbol": "DOGEUSDT", "name": "Dogecoin", "icon": "DOGE"},
    {"symbol": "AVAXUSDT", "name": "Avalanche", "icon": "AVAX"},
    {"symbol": "DOTUSDT", "name": "Polkadot", "icon": "DOT"},
    {"symbol": "LINKUSDT", "name": "Chainlink", "icon": "LINK"},
]

# Fermeture propre du client HTTP à l'arrêt de l'API
@app.on_event("shutdown")
async def shutdown_event():
    await client.aclose()

# ==========================================================================
# 4. FONCTION D'AIDE (Service Binance)
# ==========================================================================
async def fetch_crypto_data(symbol: str):
    """
    Fonction qui interroge l'API Binance ou renvoie les données du cache.
    Gère aussi l'ajout automatique de 'USDT' si nécessaire.
    """
    symbol = symbol.strip().upper()
    
    # Suffixes de paires d'échange connus sur Binance
    suffixes = ["USDT", "BTC", "ETH", "BNB", "EUR"]
    
    # Si le symbole est exactement un suffixe (ex: "BTC"), ou s'il ne se termine par aucun
    # de ces suffixes (ex: "SOL" ou "ADA"), on lui ajoute "USDT" par défaut.
    # Cela permet de transformer "BTC" en "BTCUSDT" et "SOL" en "SOLUSDT", 
    # tout en laissant "ETHBTC" ou "BTCUSDT" intacts !
    has_suffix = any(symbol.endswith(s) for s in suffixes)
    is_exact_suffix = symbol in suffixes
    
    if is_exact_suffix or not has_suffix:
        symbol = f"{symbol}USDT"
        
    now = time.time()
    
    # Étape A : Vérifier si la donnée est déjà dans le cache et encore fraîche
    if symbol in PRICE_CACHE:
        cached = PRICE_CACHE[symbol]
        if now - cached["timestamp"] < CACHE_TTL:
            return cached["data"]
            
    # Étape B : Si pas dans le cache, appeler l'API Binance
    url = f"https://api.binance.com/api/v3/ticker/24hr?symbol={symbol}"
    try:
        response = await client.get(url, timeout=5.0)
        if response.status_code == 200:
            data = response.json()
            
            # Structuration simplifiée des informations reçues
            ticker_data = {
                "symbol": data["symbol"],
                "price": float(data["lastPrice"]),
                "change_24h": float(data["priceChangePercent"]),
                "high_24h": float(data["highPrice"]),
                "low_24h": float(data["lowPrice"]),
                "volume_24h": float(data["volume"]),
                "timestamp": now
            }
            
            # Sauvegarder dans le cache
            PRICE_CACHE[symbol] = {
                "data": ticker_data,
                "timestamp": now
            }
            return ticker_data
        return None
    except Exception as e:
        # En cas de panne réseau temporaire, renvoyer l'ancienne valeur du cache si disponible
        if symbol in PRICE_CACHE:
            return PRICE_CACHE[symbol]["data"]
        return None

# ==========================================================================
# 5. ROUTES DE L'API
# ==========================================================================

@app.get("/", response_class=HTMLResponse)
def get_dashboard():
    """
    Route principale : Renvoie le tableau de bord HTML (Dashboard)
    """
    if os.path.exists("index.html"):
        with open("index.html", "r", encoding="utf-8") as file:
            return HTMLResponse(content=file.read())
    return HTMLResponse(
        content="<h1>Erreur : Fichier index.html manquant à la racine !</h1>", 
        status_code=404
    )

@app.get("/api/v1/supported")
def get_supported():
    """
    Renvoie la liste des cryptos populaires prises en charge.
    """
    return POPULAR_CRYPTOS

@app.get("/api/v1/price/{symbol}")
async def get_price(symbol: str):
    """
    Récupère le prix en direct d'une crypto.
    Exemples : /api/v1/price/btc ou /api/v1/price/ethusdt
    """
    data = await fetch_crypto_data(symbol)
    if not data:
        raise HTTPException(
            status_code=404, 
            detail=f"Symbole '{symbol}' introuvable ou invalide sur Binance (vérifiez la paire USDT)"
        )
    return data

@app.get("/api/v1/prices")
async def get_multiple_prices(symbols: str = Query(None, description="Liste de symboles séparés par des virgules")):
    """
    Récupère les prix de plusieurs cryptomonnaies d'un coup.
    Exemple : /api/v1/prices?symbols=BTC,ETH,SOL
    Si aucun symbole n'est fourni, renvoie toutes les cryptos populaires.
    """
    if not symbols:
        # Par défaut, prend la liste des cryptos populaires
        symbol_list = [c["symbol"] for c in POPULAR_CRYPTOS]
    else:
        symbol_list = [s.strip() for s in symbols.split(",") if s.strip()]
        
    results = {}
    for s in symbol_list:
        data = await fetch_crypto_data(s)
        if data:
            # Gère la clé dans le JSON de retour
            key = s.upper().strip()
            if not (key.endswith("USDT") or key.endswith("BTC") or key.endswith("ETH") or key.endswith("BNB")):
                key = f"{key}USDT"
            results[key] = data
            
    return results