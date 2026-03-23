import time
import ccxt
import telebot

# =========================
# CONFIGURAÇÕES DO USUÁRIO
# =========================
TOKEN = "8510056532:AAHvnH_Hhm7Z3P_Bc-tVOUO1joSE-ijMJy4"          # Token do BotFather
CHAT_ID = "6257245519"      # Seu chat ID (pessoa ou grupo)
INTERVALO_SEGUNDOS = 60           # Frequência de verificação
LIMIAR_DIF_BRUTA = 2.0            # Diferença mínima bruta (%) para considerar oportunidade
LIMIAR_VOLUME_USD = 10000.0       # Liquidez mínima em USD para validar oportunidade

# Pares/ativos base monitorados (você pode ajustar livremente)
ATIVOS_BASE = [
    "BTC", "ETH", "SOL", "XRP", "ADA", "MATIC", "DOGE", "DOT", "AVAX",
    "BNB", "LTC", "ATOM", "LINK", "NEAR", "APT", "ARB", "OP", "SUI",
    "FIL", "UNI"
]

# =========================
# INICIALIZAÇÃO DO TELEGRAM
# =========================
bot = telebot.TeleBot(TOKEN)

# =========================
# LISTA DE EXCHANGES (25+)
# =========================
def criar_exchanges():
    return {
        "Binance": ccxt.binance(),
        "Coinbase": ccxt.coinbasepro(),
        "Kraken": ccxt.kraken(),
        "KuCoin": ccxt.kucoin(),
        "Bitfinex": ccxt.bitfinex(),
        "Huobi": ccxt.huobi(),
        "OKX": ccxt.okx(),
        "Gate.io": ccxt.gateio(),
        "Poloniex": ccxt.poloniex(),
        "Bybit": ccxt.bybit(),
        "Bitstamp": ccxt.bitstamp(),
        "Gemini": ccxt.gemini(),
        "Bittrex": ccxt.bittrex(),
        "MEXC": ccxt.mexc(),
        "Coincheck": ccxt.coincheck(),
        "Bitget": ccxt.bitget(),
        "Upbit": ccxt.upbit(),
        "ProBit": ccxt.probit(),
        "WhiteBIT": ccxt.whitebit(),
        "LBank": ccxt.lbank(),
        "XT": ccxt.xt(),
        "Phemex": ccxt.phemex(),
        "Indodax": ccxt.indodax(),
        "MercadoBitcoin": ccxt.mercadobitcoin(),  # 🇧🇷 BRL
        "NovaDAX": ccxt.novadax()                 # 🇧🇷 BRL/USDT
    }

exchanges = criar_exchanges()

# =========================
# TAXAS ESTIMADAS (%)
# =========================
# Valores médios (maker/taker). Ajuste conforme sua pesquisa real.
taxas = {
    "Binance": 0.10,
    "Coinbase": 0.50,
    "Kraken": 0.26,
    "KuCoin": 0.10,
    "Bitfinex": 0.20,
    "Huobi": 0.20,
    "OKX": 0.08,
    "Gate.io": 0.20,
    "Poloniex": 0.20,
    "Bybit": 0.10,
    "Bitstamp": 0.50,
    "Gemini": 0.35,
    "Bittrex": 0.20,
    "MEXC": 0.20,
    "Coincheck": 0.15,
    "Bitget": 0.10,
    "Upbit": 0.25,
    "ProBit": 0.20,
    "WhiteBIT": 0.20,
    "LBank": 0.20,
    "XT": 0.20,
    "Phemex": 0.10,
    "Indodax": 0.30,
    "MercadoBitcoin": 0.30,  # estimativa
    "NovaDAX": 0.30          # estimativa
}

# =========================
# MAPEAMENTO DE SÍMBOLOS
# =========================
# Tentativas de pares por exchange (USDT/USDC/USD e variações).
def construir_mapeamento_simbolos():
    bases = ATIVOS_BASE
    m = {}
    for base in bases:
        m[base] = {
            "Binance": [f"{base}/USDT", f"{base}/BUSD", f"{base}/USDC"],
            "Coinbase": [f"{base}/USDT", f"{base}/USDC", f"{base}/USD"],
            "Kraken": [f"{base}/USDT", f"{base}/USDC", f"{base}/USD", f"{'XBT' if base=='BTC' else base}/USD"],
            "KuCoin": [f"{base}/USDT", f"{base}/USDC"],
            "Bitfinex": [f"{base}/USDT", f"{base}/USDC", f"{base}/USD"],
            "Huobi": [f"{base}/USDT", f"{base}/USDC"],
            "OKX": [f"{base}/USDT", f"{base}/USDC"],
            "Gate.io": [f"{base}/USDT", f"{base}/USDC"],
            "Poloniex": [f"{base}/USDT", f"{base}/USDC"],
            "Bybit": [f"{base}/USDT", f"{base}/USDC"],
            "Bitstamp": [f"{base}/USD"],
            "Gemini": [f"{base}/USD", f"{base}/USDT", f"{base}/USDC"],
            "Bittrex": [f"{base}/USDT", f"{base}/USDC", f"{base}/USD"],
            "MEXC": [f"{base}/USDT", f"{base}/USDC"],
            "Coincheck": [f"{base}/JPY", f"{base}/USD"],
            "Bitget": [f"{base}/USDT", f"{base}/USDC"],
            "Upbit": [f"{base}/KRW", f"{base}/USDT"],
            "ProBit": [f"{base}/USDT", f"{base}/USDC"],
            "WhiteBIT": [f"{base}/USDT", f"{base}/USDC"],
            "LBank": [f"{base}/USDT", f"{base}/USDC"],
            "XT": [f"{base}/USDT", f"{base}/USDC"],
            "Phemex": [f"{base}/USDT", f"{base}/USDC"],
            "Indodax": [f"{base}/IDR", f"{base}/USDT"],
            "MercadoBitcoin": [f"{base}/BRL"],           # BRL
            "NovaDAX": [f"{base}/BRL", f"{base}/USDT"]   # BRL e USDT
        }
    return m

SIMBOLOS_POR_EXCHANGE = construir_mapeamento_simbolos()

# =========================
# FUNÇÕES AUXILIARES
# =========================
def obter_ticker(exchange_name, exchange_obj, base):
    """
    Tenta buscar ticker para o ativo base em diferentes símbolos.
    Retorna (ticker, simbolo_usado) ou (None, None).
    """
    simbolos = SIMBOLOS_POR_EXCHANGE.get(base, {}).get(exchange_name, [])
    if not simbolos:
        simbolos = [f"{base}/USDT"]
    for simbolo in simbolos:
        try:
            t = exchange_obj.fetch_ticker(simbolo)
            if t and t.get("last"):
                return t, simbolo
        except Exception:
            continue
    return None, None

def coletar_precos_e_volume(base):
    """
    Coleta preço e volume por exchange para o ativo base.
    Retorna:
    { exchange_name: {"preco": float, "simbolo": str, "volume_usd": float} }
    """
    dados = {}
    for nome, ex in exchanges.items():
        try:
            ticker, simbolo = obter_ticker(nome, ex, base)
            if not ticker:
                continue
            preco = ticker.get("last")
            base_vol = ticker.get("baseVolume")
            quote_vol = ticker.get("quoteVolume")

            # Estimar volume em USD:
            volume_usd = 0.0
            if quote_vol:
                volume_usd = float(quote_vol)
                # Se a cotação não for USD/USDT/USDC, tentar aproximar com baseVolume * preço
                if volume_usd < 1 and base_vol and preco:
                    volume_usd = float(base_vol) * float(preco)
            elif base_vol and preco:
                volume_usd = float(base_vol) * float(preco)
            else:
                volume_usd = 0.0

            if preco and preco > 0:
                dados[nome] = {
                    "preco": float(preco),
                    "simbolo": simbolo,
                    "volume_usd": float(volume_usd)
                }
        except Exception:
            continue
    return dados

def melhor_oportunidade(dados_por_exchange):
    """
    Compara todas as exchanges e retorna a melhor oportunidade (maior diferença bruta).
    Estrutura:
    {
      "compra": "ExchangeA",
      "venda": "ExchangeB",
      "preco_compra": float,
      "preco_venda": float,
      "simbolo_compra": str,
      "simbolo_venda": str,
      "dif_bruta": float,
      "vol_compra_usd": float,
      "vol_venda_usd": float
    }
    """
    melhor = None
    nomes = list(dados_por_exchange.keys())
    for i in range(len(nomes)):
        for j in range(len(nomes)):
            if i == j:
                continue
            a = nomes[i]  # compra
            b = nomes[j]  # venda
            pa = dados_por_exchange[a]["preco"]
            pb = dados_por_exchange[b]["preco"]
            if pa and pb and pa > 0:
                dif = (pb - pa) / pa * 100.0
                if (melhor is None) or (dif > melhor["dif_bruta"]):
                    melhor = {
                        "compra": a,
                        "venda": b,
                        "preco_compra": pa,
                        "preco_venda": pb,
                        "simbolo_compra": dados_por_exchange[a]["simbolo"],
                        "simbolo_venda": dados_por_exchange[b]["simbolo"],
                        "dif_bruta": dif,
                        "vol_compra_usd": dados_por_exchange[a]["volume_usd"],
                        "vol_venda_usd": dados_por_exchange[b]["volume_usd"],
                    }
    return melhor

def calcular_lucro_liquido(oportunidade):
    """
    Calcula lucro líquido considerando taxas de trading estimadas.
    Retorna (lucro_liquido_percent, taxa_total_percent).
    """
    taxa_compra = taxas.get(oportunidade["compra"], 0.20)
    taxa_venda = taxas.get(oportunidade["venda"], 0.20)
    taxa_total = taxa_compra + taxa_venda
    lucro_liquido = oportunidade["dif_bruta"] - taxa_total
    return lucro_liquido, taxa_total

def formatar_mensagem(base, oportunidade, lucro_liquido, taxa_total):
    return (
        "🔥 Melhor oportunidade de arbitragem\n"
        f"**Par:** {base}\n\n"
        f"**Comprar em:** {oportunidade['compra']} ({oportunidade['simbolo_compra']})\n"
        f"**Preço de compra:** {oportunidade['preco_compra']:.6f}\n"
        f"**Volume (USD) compra:** {oportunidade['vol_compra_usd']:.2f}\n\n"
        f"**Vender em:** {oportunidade['venda']} ({oportunidade['simbolo_venda']})\n"
        f"**Preço de venda:** {oportunidade['preco_venda']:.6f}\n"
        f"**Volume (USD) venda:** {oportunidade['vol_venda_usd']:.2f}\n\n"
        f"**Diferença bruta:** {oportunidade['dif_bruta']:.2f}%\n"
        f"**Taxas estimadas (trading):** {taxa_total:.2f}%\n"
        f"**Lucro líquido estimado:** {lucro_liquido:.2f}%\n"
        f"**Limiar de liquidez:** >= ${LIMIAR_VOLUME_USD:,.0f}\n"
    )

# =========================
# LOOP PRINCIPAL
# =========================
def executar_bot():
    bot.send_message(CHAT_ID, "Bot de arbitragem iniciado! 🚀 Monitorando múltiplas corretoras e pares…")
    while True:
        try:
            melhor_global = None  # melhor oportunidade entre todos os ativos
            base_melhor = None

            for base in ATIVOS_BASE:
                dados = coletar_precos_e_volume(base)
                if len(dados) < 3:
                    continue

                oportunidade = melhor_oportunidade(dados)
                if not oportunidade:
                    continue

                # Checagem de limiar bruto
                if oportunidade["dif_bruta"] < LIMIAR_DIF_BRUTA:
                    continue

                # Checagem de liquidez mínima em ambas as pontas
                if (oportunidade["vol_compra_usd"] < LIMIAR_VOLUME_USD) or (oportunidade["vol_venda_usd"] < LIMIAR_VOLUME_USD):
                    continue

                lucro_liquido, taxa_total = calcular_lucro_liquido(oportunidade)
                if lucro_liquido <= 0:
                    continue

                # Selecionar a melhor entre todos os ativos
                if (melhor_global is None) or (lucro_liquido > melhor_global["lucro_liquido"]):
                    melhor_global = {
                        "oportunidade": oportunidade,
                        "lucro_liquido": lucro_liquido,
                        "taxa_total": taxa_total
                    }
                    base_melhor = base

            # Enviar alerta único (apenas a melhor oportunidade)
            if melhor_global:
                msg = formatar_mensagem(base_melhor, melhor_global["oportunidade"], melhor_global["lucro_liquido"], melhor_global["taxa_total"])
                bot.send_message(CHAT_ID, msg)
                print("[ALERTA] Mensagem enviada.")
            else:
                print("[INFO] Nenhuma oportunidade lucrativa com liquidez suficiente no momento.")

        except Exception as e:
            print(f"[ERRO LOOP] {e}")

        time.sleep(INTERVALO_SEGUNDOS)

if __name__ == "__main__":
    executar_bot()