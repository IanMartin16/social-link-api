from models.symbols import SymbolMarket
from models.basic_signals import (
    SocialAttentionItem,
    BasicSignalsMarket,
    SocialLinkBasicSignalsResponse,
)
from utils.symbol_policy import (
    ALLOWED_SOCIAL_ASSETS,
    FALLBACK_ASSETS,
    NARRATIVE_TAGS,
)


def normalize_symbol(symbol: str | None) -> str:
    return (symbol or "").strip().upper()


def attention_score_from_rank(rank: int | None, index: int = 0) -> float:
    safe_rank = rank if isinstance(rank, int) and rank > 0 else 9999

    if safe_rank <= 2:
        rank_component = 92
    elif safe_rank <= 5:
        rank_component = 84
    elif safe_rank <= 10:
        rank_component = 74
    elif safe_rank <= 25:
        rank_component = 60
    elif safe_rank <= 50:
        rank_component = 48
    else:
        rank_component = 34

    position_penalty = index * 10
    return max(18, min(100, rank_component - position_penalty))


def attention_delta_from_price_change(change, index: int = 0) -> float:
    if isinstance(change, (int, float)):
        return round(float(change), 2)

    fallback = 8 - index * 1.5
    return round(max(1, fallback), 2)


def direction_from_delta(delta: float) -> str:
    if delta > 0.1:
        return "up"
    if delta < -0.1:
        return "down"
    return "flat"


def infer_tags(symbol: str, name: str | None = None) -> list[str]:
    s = symbol.upper()
    n = (name or "").lower()
    tags: list[str] = []

    if s in {"BTC", "ETH", "SOL", "BNB", "XRP","USDT","USDC","TRX" ,"HYPE"}:
        tags.append("majors-led")
    if s in {"SOL", "ADA", "AVAX","ATOM", "NEAR", "HYPE", "BNB","TRX","DOT","BCH","XLM","VET",
    "SUI","FTM","HBAR","CRO","ICP","APT","ALGO","XTZ","EGLD","ETC","KAS","XDC","FLR","TIA","LUNC",
    "NFT","BSV","MON","STX","CFX","XPL","ULTIMA","KAIA","IOTA","TEL","PRL","XCN","CHZ","XEC","A","OZO",
    "ZANO","PEAQ","S","MINA","AIOZ","PLUME","MOVR","KAVA","ROSE","ELF","NEX","PROS","NANO","MOVE","QTC",
    "IRYS","XMR","IRYS","WEMIX","DGB","CENT"}:
        tags.append("layer1")
    if s in {"ARB","POL","OP","MNT","IMX","STRK","PROM","ZK","SOON","STAC","AZTEC"}:
        tags.append("layer2")    
    if s in {"DOGE","SHIB","PEPE","FLOKI","PENGU","M","TRUMP","币安人生","SPX","BONK","BTT","AI","CASHCAT",
    "USELESS","COCO","牛来","MARSCOIN","APEPE","TIBBIR","WIF","B","NPC","ZCAT","龙虾","LAPTOP","SHRUB",
    "ANSEM","ASTRO","BLUECHIP","FONE","AIX","ZZZ","FARTCOIN","MUBARAK","DACITY","EVMZONE","MHORSE","MELANIA",
    "TURBO","BAN","GOHOME","BRETT","GEKKO","SNEK","PNUT","LOBO","MOG","NEET","POPCAT","MEW","MOODENG",
    "WKC","AMERICA","REKT","SI","PYBOBO","BOME","PEOPLE","CATI","DEGEN","HUNDRED","ARRR","ME","NEIRO","MEME",
    "BULLA","GIGGLE","ZEREBRO","SI","ANIME","CLAUDIA","HOODINU","YZY","UTYA","DACITY","EVMZONE","DOG",
    "CHEEMS","ORDI","PURR","BIRB","MOOLAH","BANANAS31"}:
        tags.append("meme")
    if s in {"LINK", "UNI", "AAVE", "MKR", "HYPE", "PUMP","AERO","INJ","SKY","ETHFI","JUP","DEXE",
    "ASTER","MORPHO","AWETH","JST","NEXO","ENA","PUMP","CAKE","AERO","SUN","CRV","LDO","GNO","IOTA",
    "JTO","PENDLE","LIT","BTW","OHM","RAY","CRVUSD","CVX","SYRUP","ULTIMA","EDGE","COMP","TEL","DRV","RUNE",
    "BR","ZBCN","SAFO","SNX","MET","UP","RAM","EDGE","CHIP","REZ","DEBIT","ORCA","CPOOL","WELL","LUNA",
    "NXM","FLUID","SOSO","DYDX","RSR","KNTQ","ORE","RHEA","T","CAP","1INCH","NMR","VELO","BABY","MAG7.SSI",
    "BRZ","SUSHI","FLIP","TRB","BIM","DODO","ORBS","COINDEPO","GWEI","API3","LISTA","BAND","INC","MMT","TORN",
    "EV","EVAA","XTEN","CT","SAI","TREAD","UMA","YB","TAC","USUAL","SLX","SANC","QI","XDP","OSMO","OGN","AMP",
    "ZEST","ANVL","AUTO","ZRX","GMX","MAGMA","YELLOW","HUMA","KEEP","ZBT","YFI","NOXO","XVS","BARD","DEEP",
    "COW","O","SPK","FT","LCX","FOLKS","STONKBROKER","EARNUSD","GBPSAFO","HDX","AVNT","MNGO","SSV","NOW",}:
        tags.append("defi")
    if s in {"ENA", "USDT","USDC","DAI","PYUSD","USDE","USDG","USDS","USD1","RLUSD","USDD","U",
    "STABLE","RAIN","USDY","USDF","BFUSD","USDGO","ADI","USYC","A7A5","TUSD","USX","USD0","APYUSD",
    "YLDS","GHO","EURC","FDUSD","LAB","USDTB","APXUSD","SOFID","CRVUSD","REUSD","AUSD","USDAI","FRAX",
    "EURCV","GUSD","JPYSC","CASH","AVUSD","JPYC","OUSD","UUSD","FIDD","MUSD","PMUSD","MSUSD","XUSD",
    "JUPUSD","CHFAU","ZCHF","USN","PATHUSD","BUSD","YUSD","EURI","EURE","LUSD","TGBP","EUSD","BUCK",
    "USDP","USDH","USTC","SBC","USDAT","DOLA","FRXUSD","USDA","FXUSD","USDSUI","LISUSD","TRUSD",
    "FXSAVE","USDX","BRLV","USDON","CUSD","BOLD","MGLO"}:
        tags.append("stablecoin")
    if s in {"XRP","LTC","BCH","XLM","OZA","AIAT","REQ","REAL","CRED"}:
        tags.append("payments")
    if s in {"ZEC","XMR","BDX","DASH","DCR","H","ZEN","RAIL","EPIC"}:
        tags.append("privacy") 
    if s in {"BC","SHFL","GCOIN","FUN"}:
        tags.append("gambling")           
    if s in {"ETH","KAIA","NEO","FIRO","LSK","ZANO","HNT","BTR","PEAQ","NOCK","SOPH","IOST",
    "FOGO","ONG","VTHO","G","S","PROM","CORE","KII","PLUME","ZETA","MANTRA","ZK",
    "SUPER","QTUM","ONE","COTI","NEON","ZKC","ARK","SIC","ZIL","ONT","PROS","NES","METAL",
    "ASTR","ARIAX","MERL","CTC","CELO","ALT","POLYX","HEZ","CSPR","KUB","BREV","XP","XCH",
    "SIGN","BOB","XRD","DAG","BORA","CTR","RITUAL","XMR","QRL","MWC","SPLD","QANX","GALA",
    "LUMIA","MEGA","CKB","GNOT","KSM","SKL","NXPC","QRL","RON","ALEO","ORDER","GAS","BERA",
    "FLOW","KTA","ABEY","APEX","ETN","GAL","LINEA","XPR","UNP","UMIA","ANYONE","SXT","RITUAL",
    "NAORIS","XVG","FB"}:
        tags.append("smart-contracts")
    if s in {"PONS","STONK","ZORA","PAIR","META","EDU","TOSHI","MONTRA","EMBER"}:
        tags.append("launchpad")   
    if s in {"MF-ONE","ARMUSDCS","TCY","SFRXUSD","USD3","IUSD"}:
        tags.append("yield-bearing")     
    if s in {"2Z","KOGE","GPS","JELLYJELLY","BLESS","RAVE","SPACE","XPIN","AB","ARX","RIVER","FIGHT",
    "BILL","AB","ARX","RIVER","JCT"}:
        tags.append("binance alpha spotlight")   
    if s in {"FIGR_HELOC","WLFI","PAXG","XAUT","ONDO","USDY","EUTBL","BCAP","USYC","HASH","BUIDL",
    "JAAA","USTB","JTRSY","EUR","OUSG","KAU","ONYC","KAG","CARDS","PC0000031","STRCX","CRCLB","NVDAX",
    "NVDAB","PC0000015","PC0000077","PC0000027","VBILL","ACRDX","BRSRV","STRCON","FIUSD","SOXLB","SPYON",
    "SECZ","QQQON","MHYPER","BNCB","CFG","OTFY","NBISB","NVDAON","KORUB","BLKGRWON","FDIT","SPYB","RSPCX",
    "FILQ-A","TSLAON","ANTX","MUON","MAG7XON","SLVON","PRO","IXS","VEREM","MSTRX","ALFW","THBILL","SPCXB",
    "CRCLON","GGBR","ASSET","ACRED","SNDKB","PC0000097","GOOGLB","CRCLX","INTCB","SPCXX","MTBILL","TSLAX",
    "XAUM","MUB","QQQX","GOOGLX","IVVON","USTBL","PC0000033","NOPAL","PGOLD","SPYX","RNT","SHAREX"}:
        tags.append("rwa")            
    if s in {"LINK","PYHT","WIN","ON","XYO"}:
        tags.append("oracle")
    if s in {"FWA","ENS","ID","SWFTC","BLUR","ENJ",}:
        tags.append("nft")    
    if s in {"SFP","TWT","ANTFUN","EXOD","TPT","MTX","UNT"}:
        tags.append("wallets")    
    if s in {"GRX","BTSE","BP","NKYC","BCE"}:
        tags.append("cex")    
    if s in {"TAO","FET","RENDER","WLD","NIGHT","VVV","ZAMA","VIRTUAL","KAITO","UB","KITE","PIEVERSE",
    "GRASS","AKE","EIGEN","THETA","PRL","AR","AKT","TRAC","DGAI","AWE","CP","VELVET","WMTX","M87","ARC",
    "SCRT","ORBIO","UAI","AIOZ","SENT","SN51","GLM","Q","ATH","CANOPY","BNKR","FLOCK","PHALA","POD",
    "NEURAL","0G","WAL","ARKM","DATA","IO","RLC","ALLO","HOLO","SN4","QUBIC","US","AXIS","AIN","ZIG","IDOL",
    "FXNW","AIOT","VANTA","SN53","SN120","SN44","OPG","COAI","OPEN","ALCH","VR","AIPF","SWARM","IOTX","PREOPAI",
    "FLUX","VANA","SOGNI","CCD","ZIG","MAGIC","KLED","SAGA","LPT","DOS","KGEN","AUKI","NOS","ACU","TRUTH","SN64",
    "TAG","AXIS","SKYAI","LA","XNY","MY","TFUEL","AIN","OCEAN","TSC","SURPLUS","SN110","CLANKER","ELSA"}:
        tags.append("ai")    
    if s in {"GRAM","CC","GRT","QNT","HASH","FIL","ZRO","JASMY","SKR","CYS","SNT","RPL","CXO","XAN","BRIDGE",
    "DUAL","UMXM","ICNT","INIT","AT","PROVE","BICO","ESP"}:
        tags.append("infra")
    if s in {"VVS","STON","BNT","LON"}:
        tags.append("dex")
    if s in {"BAS","GENIUS","TAU","BMT","FONQ"}:
        tags.append("analytics")
    if s in {"PCI"}:
        tags.append("e-commerce")            
    if s in {"OKB","LEO","CRO","BGB","KCS","WBT","HTX","GT","MX","MBG","HSK","XT"}:
        tags.append("exchange-token")
    if s in {"PI","IMX","AXS","APE","RLB","TAKE","ZYLO","POWER","ILV","SAND","GEOD","FORM","SUPER","BEAM",
    "PC","$INF8","ARIA","NOT","DEP","LION","MPLX","MOCA","GAMA","MANA","GMT","OMI","GOMINING","BABYDOGE"}:
        tags.append("gaming")                
    if s in {"BTC","PAXG","XAUT","BEAT"}:
        tags.append("store-of-value")
    if "ethereum" in n:
        tags.append("smart-contracts")

    return list(dict.fromkeys(tags))


def derive_coverage(top_assets: list[str], tags: list[str]) -> str:
    if len(top_assets) >= 4 and len(tags) >= 4:
        return "broad"
    if len(top_assets) >= 2 and len(tags) >= 2:
        return "moderate"
    return "low"


def ensure_minimum_leaders(leaders: list[SocialAttentionItem]) -> list[SocialAttentionItem]:
    existing = {x.asset for x in leaders}
    fillers: list[SocialAttentionItem] = []

    for index, asset in enumerate(FALLBACK_ASSETS):
        if asset in existing:
            continue
        fillers.append(
            SocialAttentionItem(
                asset=asset,
                attentionScore=45 - index * 5,
                attentionDeltaPct=0,
                direction="flat",
                tags=infer_tags(asset, asset),
            )
        )

    return (leaders + fillers)[:20]


def map_trending_to_basic_signals(trending: dict, window: str = "1h", ts: str = "", assets_filter: list[str] | None = None, limit: int = 3):
    raw_coins = trending.get("coins", [])

    leaders: list[SocialAttentionItem] = []
    allowed = set(assets_filter) if assets_filter else ALLOWED_SOCIAL_ASSETS

    for index, entry in enumerate(raw_coins):
        item = entry.get("item", {})
        asset = normalize_symbol(item.get("symbol"))
        if not asset or asset not in allowed:
            continue

        change = (((item.get("data") or {}).get("price_change_percentage_24h") or {}).get("usd"))
        delta = attention_delta_from_price_change(change, index)

        leaders.append(
            SocialAttentionItem(
                asset=asset,
                attentionScore=attention_score_from_rank(item.get("market_cap_rank"), index),
                attentionDeltaPct=delta,
                direction=direction_from_delta(delta),
                tags=infer_tags(asset, item.get("name")),
            )
        )

    leaders = ensure_minimum_leaders(leaders)[: max(limit, 3)]
    top_assets = [x.asset for x in leaders[:20]]

    raw_tags = []
    for leader in leaders:
        raw_tags.extend(leader.tags)

    raw_tags = list(dict.fromkeys(raw_tags))
    narrative_tags = [tag for tag in raw_tags if tag in NARRATIVE_TAGS]
    tags = narrative_tags[:4] if narrative_tags else raw_tags[:4]

    coverage = derive_coverage(top_assets, tags)

    return SocialLinkBasicSignalsResponse(
        ok=True,
        source="social-link-coingecko-v1",
        ts=ts,
        window=window,
        market=BasicSignalsMarket(
            topAssets=top_assets,
            attentionLeaders=leaders,
            attentionLosers=[],
            tags=tags,
            coverage=coverage,
        ),
    )


def _f(v) -> float | None:
    """float seguro: None si no es numérico."""
    if isinstance(v, (int, float)):
        return float(v)
    return None


def _i(v) -> int | None:
    if isinstance(v, int):
        return v
    return None


def map_markets_to_symbols(markets: list[dict]) -> list[SymbolMarket]:
    """Reduce la respuesta cruda de /coins/markets a los campos de oro.

    Descarta: roi, atl*, market_cap_change*, last_updated, fully_diluted_valuation.
    Mapea por símbolo (uppercase) para que calce con el portal.
    """
    out: list[SymbolMarket] = []

    for m in markets or []:
        sym = (m.get("symbol") or "").strip().upper()
        if not sym:
            continue

        out.append(
            SymbolMarket(
                symbol=sym,
                name=m.get("name"),
                image=m.get("image"),
                rank=_i(m.get("market_cap_rank")),
                price=_f(m.get("current_price")),
                change24h=_f(m.get("price_change_percentage_24h")),
                high24h=_f(m.get("high_24h")),
                low24h=_f(m.get("low_24h")),
                marketCap=_f(m.get("market_cap")),
                volume24h=_f(m.get("total_volume")),
                circulatingSupply=_f(m.get("circulating_supply")),
                totalSupply=_f(m.get("total_supply")),
                maxSupply=_f(m.get("max_supply")),
                ath=_f(m.get("ath")),
                athChangePct=_f(m.get("ath_change_percentage")),
                athDate=m.get("ath_date"),
            )
        )

    return out
