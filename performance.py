import quantstats as qs
import matplotlib.pyplot as plt

import pandas as pd

from market_data import MarketDataClient, Company, Position, Portfolio

qs.extend_pandas()

class PerformanceAnalyzer:

    def __init__(self, portfolio: Portfolio, client: MarketDataClient):
        self.portfolio = portfolio
        self.client = client

    def generate_report(self, start: str, end: str, output: str, benchmark: str = 'SPY') -> None:
        portfolio_returns = self.get_portfolio_returns(start, end)

        portfolio_returns.index = portfolio_returns.index.tz_localize(None)

        benchmark_returns = self.get_benchmark_returns(start, end, benchmark)

        benchmark_returns.index = benchmark_returns.index.tz_localize(None)

        qs.reports.html(portfolio_returns, benchmark_returns, output=output)


    def get_benchmark_returns(self, start: str, end: str, benchmark: str = 'SPY') -> pd.Series:
        return self.client.get_benchmark_returns(start, end, benchmark)

    def get_portfolio_returns(self, start: str, end: str) -> pd.Series:
        return self.portfolio.get_portfolio_returns(start, end)




if __name__ == '__main__':
    client = MarketDataClient()

    aapl  = Company("AAPL", client)
    nvda  = Company("NVDA", client)
    googl = Company("GOOGL", client)
    pltr  = Company("PLTR", client)

    positions = [
        Position(aapl,  0.5),
        Position(nvda,  0.2),
        Position(googl, 0.1),
        Position(pltr,  0.2)
    ]

    portfolio = Portfolio('paper', positions)
    analyzer  = PerformanceAnalyzer(portfolio, client)
    analyzer.generate_report('2025-01-01', '2026-03-31', 'paper_report_1.html')

    pass