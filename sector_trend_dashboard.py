import datetime
import sys

import pandas as pd
import yfinance as yf
from dash import Dash, dcc, html
import dash_bootstrap_components as dbc
import plotly.express as px

# 업종별 대표 ETF 또는 대표 종목(Symbol)을 정의합니다.
SECTOR_TICKERS = {
    "정보기술": "XLK",
    "소비재": "XLY",
    "금융": "XLF",
    "헬스케어": "XLV",
    "산업재": "XLI",
    "에너지": "XLE",
    "원자재": "XLB",
    "통신서비스": "XLC",
    "부동산": "XLRE",
    "유틸리티": "XLU",
}

LOOKBACK_DAYS = 7
ANALYSIS_DAYS = 3


def fetch_sector_prices(tickers: dict) -> pd.DataFrame:
    """최근 데이터를 가져와서 업종별 종가를 하나의 DataFrame으로 구성합니다."""
    end_date = datetime.datetime.now()
    start_date = end_date - datetime.timedelta(days=LOOKBACK_DAYS)

    all_data = []
    for sector, ticker in tickers.items():
        hist = yf.download(ticker, start=start_date, end=end_date, interval="1d", progress=False)
        if hist.empty:
            raise RuntimeError(f"{ticker}({sector}) 데이터를 가져오지 못했습니다.")
        hist = hist["Close"].rename(sector)
        all_data.append(hist)

    prices = pd.concat(all_data, axis=1)
    prices = prices.dropna(how="all")
    return prices


def analyze_sector_trends(prices: pd.DataFrame) -> pd.DataFrame:
    """최근 3거래일 기준 누적 수익률과 직전 변동률을 계산합니다."""
    recent = prices.tail(ANALYSIS_DAYS)
    cumulative_return = recent.pct_change().add(1).prod() - 1
    daily_pct = recent.pct_change().iloc[1:] * 100

    analysis = pd.DataFrame(
        {
            "최근 3거래일 누적수익률": cumulative_return * 100,
            "직전일 변동률": daily_pct.iloc[-1],
        }
    )
    analysis = analysis.sort_values(by="최근 3거래일 누적수익률", ascending=False)
    return analysis.round(2)


def build_figures(prices: pd.DataFrame, analysis: pd.DataFrame):
    trends = prices.tail(ANALYSIS_DAYS)
    fig_trends = px.line(
        trends,
        x=trends.index,
        y=trends.columns,
        title="최근 3거래일 업종별 종가 추이",
        labels={"value": "종가", "variable": "업종", "index": "일자"},
    )
    fig_trends.update_layout(legend_title_text="업종", hovermode="x unified")

    fig_rank = px.bar(
        analysis.reset_index(),
        x="index",
        y="최근 3거래일 누적수익률",
        title="업종별 최근 3거래일 누적 수익률 순위",
        labels={"index": "업종", "최근 3거래일 누적수익률": "수익률 (%)"},
        color="최근 3거래일 누적수익률",
        color_continuous_scale="RdYlGn",
    )

    fig_top3 = px.bar(
        analysis.head(3).reset_index(),
        x="index",
        y="최근 3거래일 누적수익률",
        title="상위 3개 상승 업종",
        labels={"index": "업종", "최근 3거래일 누적수익률": "수익률 (%)"},
        color="최근 3거래일 누적수익률",
        color_continuous_scale="Greens",
    )

    fig_bottom3 = px.bar(
        analysis.tail(3).reset_index(),
        x="index",
        y="최근 3거래일 누적수익률",
        title="하위 3개 하락 업종",
        labels={"index": "업종", "최근 3거래일 누적수익률": "수익률 (%)"},
        color="최근 3거래일 누적수익률",
        color_continuous_scale="Reds",
    )

    return fig_trends, fig_rank, fig_top3, fig_bottom3


def create_dash_app(prices: pd.DataFrame, analysis: pd.DataFrame):
    app = Dash(__name__, external_stylesheets=[dbc.themes.BOOTSTRAP])
    fig_trends, fig_rank, fig_top3, fig_bottom3 = build_figures(prices, analysis)

    top3 = analysis.head(3)
    bottom3 = analysis.tail(3)

    app.layout = dbc.Container(
        [
            html.H1("최근 3일간 업종별 시장 동향 분석", className="my-4"),
            dbc.Row(
                [
                    dbc.Col(
                        dbc.Card(
                            [
                                dbc.CardHeader("요약"),
                                dbc.CardBody(
                                    [
                                        html.P("최근 3거래일 기준 업종별 누적 수익률을 계산하고, 상위/하위 업종을 시각화합니다."),
                                        html.P(f"데이터 수집 기간: {prices.index[0].date()} ~ {prices.index[-1].date()}"),
                                    ]
                                ),
                            ]
                        ),
                        width=12,
                    )
                ],
                className="mb-4",
            ),
            dbc.Tabs(
                [
                    dbc.Tab(
                        dbc.Container(
                            [
                                dcc.Graph(figure=fig_trends),
                                dcc.Graph(figure=fig_rank),
                            ]
                        ),
                        label="전체 업종 동향",
                    ),
                    dbc.Tab(
                        dbc.Container(
                            [
                                dcc.Graph(figure=fig_top3),
                                dbc.Row(
                                    [
                                        dbc.Col(
                                            dbc.Card(
                                                [
                                                    dbc.CardHeader("상위 3개 업종"),
                                                    dbc.CardBody(
                                                        [
                                                            html.Ul(
                                                                [
                                                                    html.Li(f"{idx}: {row['최근 3거래일 누적수익률']}%")
                                                                    for idx, row in top3.iterrows()
                                                                ]
                                                            )
                                                        ]
                                                    ),
                                                ]
                                            ),
                                            width=12,
                                        )
                                    ]
                                ),
                            ]
                        ),
                        label="Top 3 상승 업종",
                    ),
                    dbc.Tab(
                        dbc.Container(
                            [
                                dcc.Graph(figure=fig_bottom3),
                                dbc.Row(
                                    [
                                        dbc.Col(
                                            dbc.Card(
                                                [
                                                    dbc.CardHeader("하위 3개 업종"),
                                                    dbc.CardBody(
                                                        [
                                                            html.Ul(
                                                                [
                                                                    html.Li(f"{idx}: {row['최근 3거래일 누적수익률']}%")
                                                                    for idx, row in bottom3.iterrows()
                                                                ]
                                                            )
                                                        ]
                                                    ),
                                                ]
                                            ),
                                            width=12,
                                        )
                                    ]
                                ),
                            ]
                        ),
                        label="Top 3 하락 업종",
                    ),
                ]
            ),
        ],
        fluid=True,
    )
    return app


def main():
    try:
        prices = fetch_sector_prices(SECTOR_TICKERS)
    except Exception as exc:
        print("데이터를 가져오는 동안 오류가 발생했습니다:", exc)
        print("`pip install yfinance pandas dash dash-bootstrap-components plotly` 를 먼저 실행하세요.")
        sys.exit(1)

    analysis = analyze_sector_trends(prices)
    app = create_dash_app(prices, analysis)
    app.run_server(debug=True, port=8050)


if __name__ == "__main__":
    main()
