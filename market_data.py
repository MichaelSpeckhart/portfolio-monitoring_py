from dataclasses import dataclass
import pandas as pd
import numpy as np
import matplotlib.pyplot as plt
import matplotlib.animation as animation
from collections import deque

import yfinance as yf

import json

from alpaca_trade_api.rest import REST, TimeFrame
from alpaca_trade_api.common import URL
from alpaca_trade_api.stream import Stream

import unittest

from dotenv import load_dotenv

from enum import Enum

MAX_POINTS = 200
timestamps = deque(maxlen=MAX_POINTS)
spreads    = deque(maxlen=MAX_POINTS)

spread_rolling_avg = deque(maxlen=MAX_POINTS)

class TimePeriod(Enum):
    OneDay      = '1d'
    FiveDays    = '5d'
    OneMonth    = '1mo'
    ThreeMonths = '3mo'
    SixthMonths = '6mo'
    OneYear     = '1y'
    TwoYears    = '2y'
    FiveYears   = '5y'
    TenYears    = '10y'
    YearToDate  = 'ytd'
    Max         = 'max'


@dataclass
class StockPrice:
    date: str
    open: float
    high: float
    low: float
    close: float
    volume: int


@dataclass
class StockInfo:
    ticker: str
    company_name: str
    sector: str
    industry: str
    market_cap: int
    pe_ratio: float
    dividend_yield: float
    eps: float
    beta: float
    fifty_two_week_high: float
    fifty_two_week_low: float


class Company:

    def __init__(self, ticker: str, client: MarketDataClient):
        self.ticker = ticker
        self.client = client

    def get_company_info(self) -> StockInfo:
        ticker = yf.Ticker(self.ticker)
        info = ticker.info

        return StockInfo(
            ticker=self.ticker,
            company_name=info.get('longName', ''),
            sector=info.get('sector', ''),
            industry=info.get('industry', ''),  
            market_cap=info.get('marketCap', 0),
            pe_ratio=info.get('trailingPE', 0.0),
            dividend_yield=info.get('dividendYield', 0.0),
            eps=info.get('trailingEps', 0.0),
            beta=info.get('beta', 0.0),
            fifty_two_week_high=info.get('fiftyTwoWeekHigh', 0.0),
            fifty_two_week_low=info.get('fiftyTwoWeekLow', 0.0)
        )

    def get_bars(self, start: str, end: str) -> pd.DataFrame:
        return self.client.get_bars(self.ticker, start, end)
        pass

    def get_returns(self, start: str, end: str) -> pd.Series:
        return self.client.get_returns(self.ticker, start, end)
        pass
        


class Portfolio:
    def __init__(self, name: str, positions: list[Position]):
        total = sum(p.weight for p in positions)

        if not abs(total - 1.0) < 1e-9:
            raise ValueError(f"Weights must sum to 1.0, got {total}")

        self.name = name
        self.positions = positions

    def get_returns_dataframe(self, start: str, end: str) -> pd.DataFrame:
        """
        
        """


        returns = [p.company.get_returns(start, end) for p in self.positions]

        return pd.concat(returns, axis=1)


        pass

    def get_portfolio_returns(self, start: str, end: str) -> pd.Series:
        """ Returns the sum of the company return * their weight in the portfolio 
            (c1_return * c1_weight) + (c2_return * c2_weight) + ... + (cn_return * cn_weight)
        """
        
        weighted = [p.get_weighted_returns(start, end) for p in self.positions]

        return pd.concat(weighted, axis=1).sum(axis=1).rename(self.name)
    
        pass
    

@dataclass
class Position:
    company: Company
    weight: float

    def get_weighted_returns(self, start: str, end: str) -> pd.Series:
        return self.company.get_returns(start, end) * self.weight


class FactorData:

    def __init__(self):
        pass

class MarketDataClient:


    def __init__(self):
        load_dotenv()
        self.api = REST()

    def get_info(self, ticker: str):
        pass

    def get_bars(self, ticker: str, start: str, end: str, timeframe: TimeFrame = TimeFrame.Month) -> pd.DataFrame:
        return self.api.get_bars(ticker, timeframe, start, end, adjustment='raw').df  
    
    def get_returns(self, ticker: str, start: str, end: str, timeframe: TimeFrame = TimeFrame.Month) -> pd.Series:
        bars = self.get_bars(ticker, start, end, timeframe)

        #print(bars.columns.to_list())

        return bars['close'].pct_change().dropna().rename(ticker)

    def get_multi_returns(self, tickers: list[str], start: str, end: str) -> pd.DataFrame:
        return pd.concat(
            [self.get_returns(t, start, end) for t in tickers], axis=1
        ).dropna()
    
    def get_benchmark_returns(self, start: str, end: str, benchmark: str = 'SPY') -> pd.Series:
        return self.get_returns(benchmark, start, end)

    def get_factor_data(self, start: str, end: str) -> pd.DataFrame:
        import pandas_datareader.data as web
        factors = web.DataReader('F-F_Research_Data_5_Factors_2x3',
                                 'famafrench', start, end)[0]
        return factors / 100



class MarketDataClientTest(unittest.TestCase):
    
    def test_get_bars_single_ticker(self):
        ticker  = 'AAPL'
        start   = '2026-03-30'
        end     = '2026-03-31'

        data_client = MarketDataClient()

        dataframe = data_client.get_bars(ticker, start, end)

        # print(dataframe)

    def test_get_returns_single_ticket(self):
        ticker  = 'AAPL'
        start   = '2026-03-30'
        end     = '2026-03-31'

        data_client = MarketDataClient()

        series = data_client.get_returns(ticker, start, end)
        #print(series)

    def test_get_returns_multi_tickers(self):
        tickers = ['AAPL', 'TSLA', 'SPY', 'GOOGL', 'NVDA']
        start   = '2026-03-30'
        end     = '2026-03-31'

        data_client = MarketDataClient()

        df = data_client.get_multi_returns(tickers, start, end)

        #df.sort_values()

        # print(df)

    def test_get_factors(self):
        start   = '2026-03-01'
        end     = '2026-03-31'

        data_client = MarketDataClient()

        #df = data_client.get_factor_data(start, end)


    def test_get_benchmark_returns(self):
        start   = '2026-03-01'
        end     = '2026-03-31'

        data_client = MarketDataClient()

        benchmark = data_client.get_benchmark_returns(start, end)

        assert(benchmark.empty == False)
        vals = benchmark.to_list()

        arr = np.array(vals)

        avg = np.mean(arr)

        #print(avg)


    def test_portfolio_weighted_returns(self):

        client = MarketDataClient()

        aapl    = Company("AAPL", client)
        nvda    = Company("NVDA", client)
        cvx     = Company("CVX", client)
        googl   = Company("GOOGL", client)
        broadcom = Company("AVGO", client)



        positions : list[Position] = [
            Position(aapl, 0.5), Position(googl, 0.1), Position(nvda, 0.2), Position(broadcom, 0.2)
        ]

        portfolio = Portfolio('paper', positions)

        start   = '2026-03-01'
        end     = '2026-03-31'

        weighted_returns = portfolio.get_portfolio_returns(start, end)

        # weighted_returns.plot(title=portfolio.name)
        # plt.axhline(0, color='red', linewidth=0.8)
        # plt.ylabel('Daily Return')
        # plt.tight_layout()
        # plt.show()

    def test_get_company_stock_info(self):
        client = MarketDataClient()

        aapl    = Company("AAPL", client)

        info = aapl.get_company_info()

        print(f'{aapl.ticker} Market Cap: ${info.market_cap:,.2f}')

        








