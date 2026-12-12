from abc import ABC, abstractmethod

class BaseStrategy(ABC):
    """基本戦略クラス"""

    def __init__(self, **params):
        self.params = params

    @abstractmethod
    def generate_signals(self, df):
        """シグナル生成（実装必須）"""
        pass

    def get_name(self):
        return self.__class__.__name__

class MAStrategy(BaseStrategy):
    """移動平均クロスオーバー戦略（20日×50日）"""

    def __init__(self, short_window=20, long_window=50):
        super().__init__(short_window=short_window, long_window=long_window)
        self.short_window = short_window
        self.long_window = long_window

    def generate_signals(self, df):
        if df is None or len(df) == 0:
            return df

        if f'sma{self.short_window}' not in df.columns or f'sma{self.long_window}' not in df.columns:
            return df

        df['position'] = 0
        for i in range(1, len(df)):
            prev_short = df.iloc[i-1].get(f'sma{self.short_window}')
            prev_long = df.iloc[i-1].get(f'sma{self.long_window}')
            curr_short = df.iloc[i].get(f'sma{self.short_window}')
            curr_long = df.iloc[i].get(f'sma{self.long_window}')

            if prev_short is not None and prev_long is not None:
                if prev_short <= prev_long and curr_short > curr_long:
                    df.at[df.index[i], 'position'] = 1
                elif prev_short >= prev_long and curr_short < curr_long:
                    df.at[df.index[i], 'position'] = -1

        return df

class RSIStrategy(BaseStrategy):
    """RSI戦略（相対力指数）"""

    def __init__(self, period=14, overbought=70, oversold=30):
        super().__init__(period=period, overbought=overbought, oversold=oversold)
        self.period = period
        self.overbought = overbought
        self.oversold = oversold

    def generate_signals(self, df):
        if df is None or len(df) == 0 or 'rsi' not in df.columns:
            return df

        df['position'] = 0
        for i in range(1, len(df)):
            rsi = df.iloc[i].get('rsi')

            if rsi is not None:
                if rsi < self.oversold:
                    df.at[df.index[i], 'position'] = 1
                elif rsi > self.overbought:
                    df.at[df.index[i], 'position'] = -1

        return df

class MACDStrategy(BaseStrategy):
    """MACD戦略（移動平均収束拡散）"""

    def __init__(self, fast=12, slow=26, signal=9):
        super().__init__(fast=fast, slow=slow, signal=signal)
        self.fast = fast
        self.slow = slow
        self.signal = signal

    def generate_signals(self, df):
        if df is None or len(df) == 0:
            return df

        if 'macd' not in df.columns or 'macd_signal' not in df.columns:
            return df

        df['position'] = 0
        for i in range(1, len(df)):
            prev_macd = df.iloc[i-1].get('macd')
            prev_signal = df.iloc[i-1].get('macd_signal')
            curr_macd = df.iloc[i].get('macd')
            curr_signal = df.iloc[i].get('macd_signal')

            if prev_macd is not None and prev_signal is not None:
                if prev_macd <= prev_signal and curr_macd > curr_signal:
                    df.at[df.index[i], 'position'] = 1
                elif prev_macd >= prev_signal and curr_macd < curr_signal:
                    df.at[df.index[i], 'position'] = -1

        return df

class BollingerBandsStrategy(BaseStrategy):
    """ボリンジャーバンド戦略"""

    def __init__(self, period=20, std_dev=2):
        super().__init__(period=period, std_dev=std_dev)
        self.period = period
        self.std_dev = std_dev

    def generate_signals(self, df):
        if df is None or len(df) == 0:
            return df

        if 'bb_upper' not in df.columns or 'bb_lower' not in df.columns:
            return df

        df['position'] = 0
        for i in range(len(df)):
            close = df.iloc[i].get('close')
            upper = df.iloc[i].get('bb_upper')
            lower = df.iloc[i].get('bb_lower')

            if close is not None and upper is not None and lower is not None:
                if close < lower:
                    df.at[df.index[i], 'position'] = 1
                elif close > upper:
                    df.at[df.index[i], 'position'] = -1

        return df

def get_strategy(strategy_name, **params):
    """戦略ファクトリー"""
    strategies = {
        'ma': MAStrategy,
        'rsi': RSIStrategy,
        'macd': MACDStrategy,
        'bollinger': BollingerBandsStrategy
    }

    strategy_class = strategies.get(strategy_name.lower())
    if strategy_class is None:
        raise ValueError(f"Unknown strategy: {strategy_name}")

    return strategy_class(**params)
