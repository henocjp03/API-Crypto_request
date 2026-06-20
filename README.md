# 🚀 API Crypto-Devises Locale (Version Débutant)

Bienvenue dans ce projet d'**API de récupération du prix des crypto-monnaies (paires `___USDT`)**. 

Ce projet a été conçu pour être **très facile à lire et à comprendre** pour les personnes débutantes en développement. Tout le code backend (Python/FastAPI) est réuni dans un seul fichier, et tout le code frontend (Dashboard) est réuni dans un autre fichier unique.

---

## 📁 Structure du Projet

Le projet contient seulement ces fichiers à la racine :
* 🐍 [api_crypto.py](file:///c:/Users/kemad/Documents/GitHub/API-Crypto_request/api_crypto.py) : Le serveur FastAPI (gestion de la connexion à Binance, cache et routes API).
* 🎨 [index.html](file:///c:/Users/kemad/Documents/GitHub/API-Crypto_request/index.html) : L'interface web de démonstration (Dashboard client avec exemples de code).
* 📦 [requirements.txt](file:///c:/Users/kemad/Documents/GitHub/API-Crypto_request/requirements.txt) : Liste des 3 packages Python nécessaires pour faire tourner le projet.

---

## ⚡ Démarrage Rapide (En local)

### Étape 1 : Installer les dépendances
Ouvrez votre terminal dans ce dossier et tapez :
```bash
pip install -r requirements.txt
```

### Étape 2 : Lancer le serveur d'API
Démarrez l'API avec la commande suivante :
```bash
uvicorn api_crypto:app --reload
```
*Note : Le paramètre `--reload` permet à l'API de se relancer automatiquement dès que vous modifiez le code du fichier Python.*

### Étape 3 : Ouvrir le Dashboard
Une fois le serveur démarré, ouvrez simplement votre navigateur et allez sur :
👉 **[http://localhost:8000](http://localhost:8000)**

Vous verrez un magnifique tableau de bord sombre avec des effets néon affichant les prix en direct.

---

## 🛠️ Comment fonctionne l'API ?

L'API offre trois routes principales que vous pouvez tester dans votre navigateur ou via vos applications :

1. **Obtenir le prix d'une crypto** : 
   `GET http://localhost:8000/api/v1/price/{symbole}`
   * Exemple : `http://localhost:8000/api/v1/price/BTC`
   * Si vous écrivez seulement `BTC`, l'API est intelligente et va chercher `BTCUSDT` pour vous sur Binance.

2. **Obtenir plusieurs prix en un seul appel** :
   `GET http://localhost:8000/api/v1/prices?symbols=BTC,ETH,SOL`
   * Pratique pour éviter de faire 10 appels réseau différents depuis votre application mobile ou PC !

3. **Liste des devises populaires** :
   `GET http://localhost:8000/api/v1/supported`
   * Renvoie la liste par défaut des devises configurées dans le tableau de bord.

---

## 🧠 Concepts clés expliqués simplement

### 1. Pourquoi le "CORS" est activé ?
Dans [api_crypto.py](file:///c:/Users/kemad/Documents/GitHub/API-Crypto_request/api_crypto.py), vous trouverez le bloc `CORSMiddleware`.
Par défaut, les navigateurs web interdisent à un site web de faire des requêtes vers un autre domaine. Activer le CORS (`allow_origins=["*"]`) dit à votre API : *"J'accepte que des sites web extérieurs, des applications mobiles ou des logiciels PC m'envoient des requêtes et lisent mes réponses"*. C'est essentiel pour que vos futurs projets puissent utiliser cette API !

### 2. Le cache mémoire (TTL)
Pour éviter de saturer l'API de Binance (ce qui provoquerait un bannissement temporaire de votre adresse IP), nous stockons temporairement les prix récupérés dans un dictionnaire Python `PRICE_CACHE`.
Si vous demandez le prix du `BTC` et que quelqu'un d'autre (ou votre application) le redemande moins de 3 secondes après, l'API renvoie instantanément le prix stocké en mémoire sans interroger Binance à nouveau. C'est ultra-rapide et sécurisé.

---

## 📱 Utilisation dans vos applications (Web, PC, Mobile)

Le tableau de bord intègre un **générateur de code dynamique**. 

1. Ouvrez le Dashboard sur **[http://localhost:8000](http://localhost:8000)**.
2. Cliquez sur n'importe quelle carte crypto (par exemple **Solana (SOL)**).
3. Regardez la section **"Code Client pour vos projets"** sur la droite.
4. Les onglets vous proposent des codes prêts à être copiés-collés pour :
   * **Web** : Code JavaScript natif (`fetch`).
   * **PC (Python)** : Script Python utilisant la bibliothèque moderne `httpx`.
   * **PC (C#)** : Code C# avec `HttpClient` pour vos applications Windows (WPF, Console, Unity).
   * **Mobile (Flutter)** : Code Dart avec le package populaire `Dio`.
   * **Mobile (iOS/Swift)** : Code Swift standard avec `URLSession`.
