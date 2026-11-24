class ExchangeConnector:
    def place_order(self, symbol, side, quantity):
        raise NotImplementedError("live connectors ship in the paid edition")

    def stream_prices(self, symbol):
        raise NotImplementedError("live connectors ship in the paid edition")
