from bybit_mcp.application.analysis_service import AnalysisService
from bybit_mcp.application.kline_service import KlineService
from bybit_mcp.application.overview_service import OverviewService
from tests.conftest import FakeKlineProvider


def test_overview_aggregates(fixture_candles, settings):
    provider = FakeKlineProvider(fixture_candles)
    kline_service = KlineService(provider, settings)
    analysis_service = AnalysisService(settings)
    overview = OverviewService(kline_service, analysis_service, settings)

    result = overview.get_market_overview("BTCUSDT", include_candles=False, candles_tail=5)

    assert result["symbol"] == "BTCUSDT"
    assert result["category"] == "spot"
    assert result["quote"]["candles_count"] == 500
    assert len(result["quote"]["candles_tail"]) == 5
    assert "summary" in result
    assert isinstance(result["warnings"], list)
