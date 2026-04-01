import pandas as pd
import numpy as np
import matplotlib.pyplot as plt

import yfinance as yf

import json

from alpaca_trade_api.rest import REST, TimeFrame
from alpaca_trade_api.common import URL
from alpaca_trade_api.stream import Stream

from dotenv import load_dotenv

from enum import Enum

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




class CompanyInfo:

    
    def __init__(self, company_name):
        self.company_name = company_name

    def get_company_info_raw(self) -> dict:
        """ This is getting the company info as a dictionary """
        ticker = yf.Ticker(self.company_name)

        info = ticker.info

        return info
    

    def get_company_info_json(self, indent: int) -> str:
        ticker = yf.Ticker(self.company_name)

        info = ticker.info

        return json.dumps(info, indent=indent)
    

    def get_prices_as_dataframe(self, period='1mo') -> pd.DataFrame:
        ticker = yf.Ticker(self.company_name)

        prices = ticker.history(period = period)

        return prices


async def trade_callback(t):
    print('trade', t)


async def quote_callback(q):
    print('quote', q)


if __name__ == '__main__':
    import logging
    logging.basicConfig(level=logging.DEBUG)

    load_dotenv()

    api = REST()

    # Strip /v2 — Stream needs the base host only, not the REST API path
    base_url = api._base_url.rstrip('/').removesuffix('/v2')

    stream = Stream(
        key_id=api._key_id,
        secret_key=api._secret_key,
        base_url=URL(base_url),
        data_feed='iex',
    )

    # stream.subscribe_trades(trade_callback, 'AAPL')
    # stream.subscribe_quotes(quote_callback, 'IBM')
    stream.subscribe_crypto_quotes(quote_callback, 'ETH/USD')

    stream.run()







