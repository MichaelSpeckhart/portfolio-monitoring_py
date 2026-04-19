import unittest
from market_data import Portfolio, MarketDataClient, Company, Position
import riskfolio as rf

from typing import List
import seaborn as sb
import matplotlib.pyplot as plt


class MultiRiskAnalyzer:

    def __init__(self, client: MarketDataClient):
        self.client = client
        pass



    pass


class PortfolioRiskAnalyzer:

    def __init__(self, portfolio: Portfolio, client: MarketDataClient):
        self.portfolio = portfolio
        self.client = client
        pass


    def sharpe_ratio(self, start: str, end: str) -> None:
        
        portfolio_returns = self.portfolio.get_portfolio_returns(start, end)

        sharpe = rf.Sharpe(returns=portfolio_returns)
        
    

        print(sharpe)
        pass

    def volatility(self, start: str, end: str) -> None:
        portfolio_returns = self.portfolio.get_portfolio_returns(start, end)

        #print(portfolio_returns)

        matrix = rf.var_info_matrix(self.portfolio.get_returns_dataframe(start, end))

        print(matrix)
        
        pass

    def position_correlations(self, start: str, end: str) -> None:
        portfolio_returns = self.portfolio.get_returns_dataframe(start, end)

        matrix = rf.var_info_matrix(portfolio_returns, bins_info="FD", normalize=True)

        heatmap = sb.heatmap(matrix, annot=True, cmap=sb.cubehelix_palette(as_cmap=True))
        heatmap.xaxis.tick_top()
        plt.show()

    def minimum_variance(self, start: str, end: str) -> None:
        portfolio_returns = self.portfolio.get_returns_dataframe(start, end)
        rf_portfolio = rf.Portfolio(returns=portfolio_returns)


        pass

    
        
        



class RiskAnalyzerTest(unittest.TestCase):

    @classmethod
    def setUpClass(cls):
        """
        Docstring for setUpClass
        
        :param cls: Description
        """

        cls.client  = MarketDataClient()

        aapl    = Company("AAPL", cls.client)
        nvda    = Company("NVDA", cls.client)
        cvx     = Company("CVX", cls.client)
        googl   = Company("GOOGL", cls.client)
        broadcom = Company("AVGO", cls.client)

        cls.positions : list[Position] = [
            Position(aapl, 0.5), Position(googl, 0.1), Position(nvda, 0.2), Position(broadcom, 0.2)
        ]

        cls.portfolio = Portfolio('paper', cls.positions)

        cls.start = '2025-03-03'
        cls.end = '2026-03-01'


        return super().setUpClass()
    
    @classmethod
    def tearDownClass(cls):
        print("Cleaning Up Tests...")
        return super().tearDownClass()
    

    def test_portfolio_returns(cls):
        analyzer = PortfolioRiskAnalyzer(cls.portfolio, cls.client)

        analyzer.position_correlations(cls.start, cls.end)
        pass