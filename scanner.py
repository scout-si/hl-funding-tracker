"""Scan Hyperliquid markets for extreme funding rates."""
import logging
from dataclasses import dataclass
from hyperliquid.info import Info
from hyperliquid.utils import constants

log = logging.getLogger(__name__)

@dataclass
class MarketFunding:
    coin: str
    funding_rate: float       # per hour, signed
    abs_funding: float
    mid_price: float
    max_leverage: int
    sz_decimals: int
    volume_24h: float = 0.0

def get_info() -> Info:
    return Info(constants.MAINNET_API_URL, skip_ws=True)

def scan_funding_rates(info: Info) -> list[MarketFunding]:
    """Fetch funding rates and prices for all perp markets."""
    try:
        meta = info.meta()
        mids = info.all_mids()
        # meta_and_asset_ctxs gives funding rates
        ctx = info.meta_and_asset_ctxs()
        universe = ctx[0]["universe"]
        asset_ctxs = ctx[1]
    except Exception as e:
        log.error(f"Failed to fetch market data: {e}")
        return []

    results = []
    for asset_info, asset_ctx in zip(universe, asset_ctxs):
        coin = asset_info["name"]
        try:
            funding = float(asset_ctx.get("funding", 0))
            mid = float(mids.get(coin, 0))
            if mid == 0:
                continue
            volume = float(asset_ctx.get("dayNtlVlm", 0))
            results.append(MarketFunding(
                coin=coin,
                funding_rate=funding,
                abs_funding=abs(funding),
                mid_price=mid,
                max_leverage=int(asset_info.get("maxLeverage", 1)),
                sz_decimals=int(asset_info.get("szDecimals", 0)),
                volume_24h=volume,
            ))
        except (ValueError, KeyError) as e:
            log.debug(f"Skipping {coin}: {e}")

    results.sort(key=lambda m: m.abs_funding, reverse=True)
    return results

def filter_opportunities(markets: list[MarketFunding], min_rate: float) -> list[MarketFunding]:
    """Return markets with |funding| >= min_rate and sufficient volume."""
    import config as cfg
    return [m for m in markets if m.abs_funding >= min_rate and m.volume_24h >= cfg.MIN_MARKET_VOLUME_24H]
