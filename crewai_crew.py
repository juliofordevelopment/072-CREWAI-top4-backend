from crewai import Agent, Task, Crew, Process, LLM
from crewai.tools import tool
from pydantic import BaseModel, Field
from typing import List


# ==============================================================
# SIMULATED DATA (same as in the original notebook)
# In production, you would replace these with real API calls
# to financial data providers like Alpha Vantage or Yahoo Finance.
# ==============================================================

FINANCIAL_DATA = {
    "NovaTech Solutions": {
        "ticker": "NVTS",
        "industry": "Cloud Computing / AI",
        "market_cap": "$8.2B",
        "revenue_2025": "$1.2B",
        "revenue_growth_yoy": "+42%",
        "net_income": "$180M",
        "profit_margin": "15%",
        "debt_to_equity": 0.3,
        "free_cash_flow": "$220M",
        "pe_ratio": 45.6,
        "earnings_surprise_last_quarter": "+12%",
    },
    "RetailMax Corp": {
        "ticker": "RMXC",
        "industry": "Retail / Department Stores",
        "market_cap": "$1.1B",
        "revenue_2025": "$3.8B",
        "revenue_growth_yoy": "-8%",
        "net_income": "-$120M (loss)",
        "profit_margin": "-3.2%",
        "debt_to_equity": 2.8,
        "free_cash_flow": "-$85M",
        "pe_ratio": "N/A (negative earnings)",
        "earnings_surprise_last_quarter": "-18%",
    },
    "SteadyBank Financial": {
        "ticker": "SBFN",
        "industry": "Banking / Financial Services",
        "market_cap": "$22B",
        "revenue_2025": "$5.4B",
        "revenue_growth_yoy": "+6%",
        "net_income": "$1.1B",
        "profit_margin": "20.4%",
        "debt_to_equity": 1.2,
        "free_cash_flow": "$900M",
        "pe_ratio": 12.3,
        "earnings_surprise_last_quarter": "+3%",
    },
}

MARKET_DATA = {
    "NovaTech Solutions": {
        "current_price": "$187.50",
        "52_week_high": "$205.00",
        "52_week_low": "$98.00",
        "50_day_moving_avg": "$175.20",
        "200_day_moving_avg": "$152.80",
        "price_vs_50_day_ma": "Above (bullish signal)",
        "price_vs_200_day_ma": "Above (bullish signal)",
        "rsi_14_day": 62,
        "avg_daily_volume": "8.5M shares",
        "volume_trend": "Increasing — 20% above 30-day average",
        "beta": 1.4,
        "price_change_1_month": "+8.3%",
        "price_change_6_months": "+35.1%",
    },
    "RetailMax Corp": {
        "current_price": "$12.30",
        "52_week_high": "$34.50",
        "52_week_low": "$10.80",
        "50_day_moving_avg": "$15.40",
        "200_day_moving_avg": "$22.10",
        "price_vs_50_day_ma": "Below (bearish signal)",
        "price_vs_200_day_ma": "Below (bearish signal)",
        "rsi_14_day": 28,
        "avg_daily_volume": "2.1M shares",
        "volume_trend": "Spike on heavy selling — 85% above average",
        "beta": 1.8,
        "price_change_1_month": "-15.2%",
        "price_change_6_months": "-48.7%",
    },
    "SteadyBank Financial": {
        "current_price": "$67.80",
        "52_week_high": "$72.00",
        "52_week_low": "$58.50",
        "50_day_moving_avg": "$65.90",
        "200_day_moving_avg": "$63.40",
        "price_vs_50_day_ma": "Slightly above (neutral-bullish)",
        "price_vs_200_day_ma": "Above (bullish signal)",
        "rsi_14_day": 52,
        "avg_daily_volume": "3.2M shares",
        "volume_trend": "Stable — in line with average",
        "beta": 0.8,
        "price_change_1_month": "+2.1%",
        "price_change_6_months": "+9.5%",
    },
}

NEWS_DATA = {
    "NovaTech Solutions": {
        "recent_headlines": [
            "NovaTech Q4 earnings beat estimates by 12%",
            "NovaTech announces $500M AI infrastructure expansion",
            "Analyst upgrades NovaTech to Strong Buy citing AI tailwinds",
            "NovaTech partners with major cloud provider for enterprise AI",
        ],
        "analyst_consensus": "Strong Buy (18 of 22 analysts)",
        "average_price_target": "$215.00",
        "insider_activity": "CEO purchased 50,000 shares last month",
        "social_media_sentiment": "Very positive — trending on financial forums",
    },
    "RetailMax Corp": {
        "recent_headlines": [
            "RetailMax reports 5th consecutive quarterly loss",
            "RetailMax closing 120 stores nationwide amid declining foot traffic",
            "Credit agency downgrades RetailMax debt to junk status",
            "RetailMax CEO resigns; board searching for replacement",
        ],
        "analyst_consensus": "Strong Sell (15 of 19 analysts)",
        "average_price_target": "$8.00",
        "insider_activity": "CFO sold 200,000 shares in the past 3 months",
        "social_media_sentiment": "Very negative — bankruptcy speculation trending",
    },
    "SteadyBank Financial": {
        "recent_headlines": [
            "SteadyBank reports solid Q4 with 6% revenue growth",
            "SteadyBank increases quarterly dividend by 5%",
            "SteadyBank expands digital banking platform to 3 new states",
            "Federal Reserve signals stable rate environment — positive for banks",
        ],
        "analyst_consensus": "Buy (12 of 18 analysts)",
        "average_price_target": "$75.00",
        "insider_activity": "Board members purchased shares at recent prices",
        "social_media_sentiment": "Mildly positive — seen as safe dividend play",
    },
}


# ==============================================================
# TOOLS — Functions that agents can call to look up data
# ==============================================================

@tool("get_financial_data")
def get_financial_data(company_name: str) -> str:
    """Get fundamental financial data for a company.

    Returns revenue, profits, debt ratios, earnings, and other
    key financial metrics needed for fundamental analysis.

    Args:
        company_name: The name of the company (e.g., 'NovaTech Solutions').
    """
    data = FINANCIAL_DATA.get(company_name)
    if not data:
        return f"No financial data found for '{company_name}'."

    result = f"Financial Data for {company_name} ({data['ticker']}):\n"
    result += f"  Industry: {data['industry']}\n"
    result += f"  Market Cap: {data['market_cap']}\n"
    result += f"  Revenue (2025): {data['revenue_2025']}\n"
    result += f"  Revenue Growth (YoY): {data['revenue_growth_yoy']}\n"
    result += f"  Net Income: {data['net_income']}\n"
    result += f"  Profit Margin: {data['profit_margin']}\n"
    result += f"  Debt-to-Equity: {data['debt_to_equity']}\n"
    result += f"  Free Cash Flow: {data['free_cash_flow']}\n"
    result += f"  P/E Ratio: {data['pe_ratio']}\n"
    result += f"  Last Earnings Surprise: {data['earnings_surprise_last_quarter']}"
    return result


@tool("get_market_data")
def get_market_data(company_name: str) -> str:
    """Get stock price and technical market data for a company.

    Returns current price, moving averages, RSI, volume trends,
    and other technical indicators needed for technical analysis.

    Args:
        company_name: The name of the company (e.g., 'NovaTech Solutions').
    """
    data = MARKET_DATA.get(company_name)
    if not data:
        return f"No market data found for '{company_name}'."

    result = f"Market Data for {company_name}:\n"
    result += f"  Current Price: {data['current_price']}\n"
    result += f"  52-Week High: {data['52_week_high']}\n"
    result += f"  52-Week Low: {data['52_week_low']}\n"
    result += f"  50-Day Moving Avg: {data['50_day_moving_avg']}\n"
    result += f"  200-Day Moving Avg: {data['200_day_moving_avg']}\n"
    result += f"  Price vs 50-Day MA: {data['price_vs_50_day_ma']}\n"
    result += f"  Price vs 200-Day MA: {data['price_vs_200_day_ma']}\n"
    result += f"  RSI (14-day): {data['rsi_14_day']}\n"
    result += f"  Avg Daily Volume: {data['avg_daily_volume']}\n"
    result += f"  Volume Trend: {data['volume_trend']}\n"
    result += f"  Beta: {data['beta']}\n"
    result += f"  1-Month Price Change: {data['price_change_1_month']}\n"
    result += f"  6-Month Price Change: {data['price_change_6_months']}"
    return result


@tool("get_company_news")
def get_company_news(company_name: str) -> str:
    """Get recent news, analyst opinions, and sentiment data for a company.

    Returns recent headlines, analyst consensus, price targets,
    insider trading activity, and social media sentiment.

    Args:
        company_name: The name of the company (e.g., 'NovaTech Solutions').
    """
    data = NEWS_DATA.get(company_name)
    if not data:
        return f"No news data found for '{company_name}'."

    result = f"News & Sentiment for {company_name}:\n"
    result += f"  Recent Headlines:\n"
    for headline in data['recent_headlines']:
        result += f"    - {headline}\n"
    result += f"  Analyst Consensus: {data['analyst_consensus']}\n"
    result += f"  Average Price Target: {data['average_price_target']}\n"
    result += f"  Insider Activity: {data['insider_activity']}\n"
    result += f"  Social Media Sentiment: {data['social_media_sentiment']}"
    return result


# ==============================================================
# STRUCTURED OUTPUT MODELS
# ==============================================================

class FundamentalAnalysis(BaseModel):
    company: str = Field(description="Company name")
    financial_health: str = Field(description="Overall assessment: Strong, Moderate, or Weak")
    revenue_trend: str = Field(description="Assessment of revenue growth trajectory")
    profitability_assessment: str = Field(description="Assessment of profit margins and earnings")
    debt_assessment: str = Field(description="Assessment of debt levels and financial risk")
    key_strengths: List[str] = Field(description="Key financial strengths")
    key_risks: List[str] = Field(description="Key financial risks")
    fundamental_score: int = Field(description="Score from 1 (very weak) to 100 (very strong)")


class TechnicalAnalysis(BaseModel):
    company: str = Field(description="Company name")
    price_trend: str = Field(description="Overall trend: Bullish, Neutral, or Bearish")
    momentum_assessment: str = Field(description="Assessment of price momentum and RSI")
    moving_average_analysis: str = Field(description="Analysis of price vs. moving averages")
    volume_analysis: str = Field(description="Assessment of trading volume and trends")
    key_levels: str = Field(description="Key support and resistance price levels")
    technical_score: int = Field(description="Score from 1 (very bearish) to 100 (very bullish)")


class SentimentAnalysis(BaseModel):
    company: str = Field(description="Company name")
    overall_sentiment: str = Field(description="Very Positive, Positive, Neutral, Negative, or Very Negative")
    news_summary: str = Field(description="Summary of recent news and its likely impact")
    analyst_opinion: str = Field(description="Summary of analyst consensus and price targets")
    insider_assessment: str = Field(description="Assessment of insider buying/selling activity")
    sentiment_score: int = Field(description="Score from 1 (very negative) to 100 (very positive)")


class InvestmentRecommendation(BaseModel):
    company: str = Field(description="Company name")
    recommendation: str = Field(description="Strong Buy, Buy, Hold, Sell, or Strong Sell")
    confidence_level: str = Field(description="Confidence: High, Medium, or Low")
    fundamental_score: int = Field(description="Score from fundamental analysis")
    technical_score: int = Field(description="Score from technical analysis")
    sentiment_score: int = Field(description="Score from sentiment analysis")
    overall_score: int = Field(description="Weighted average score from 1 to 100")
    reasoning: List[str] = Field(description="Key reasons supporting the recommendation")
    risk_factors: List[str] = Field(description="Key risks that could affect this recommendation")


# ==============================================================
# THE MAIN FUNCTION — Run an analysis for a company
# ==============================================================

def run_analysis(company: str) -> dict:
    """
    Run the full CrewAI financial analysis for a given company.
    Returns a dictionary with the analysis results.
    """

    # Configure the LLM
    llm = LLM(model="openai/gpt-4o-mini", temperature=0)

    # --- Create the 4 Agents ---
    fundamental_analyst = Agent(
        role="Fundamental Financial Analyst",
        goal=(
            "Analyze a company's financial health by examining revenue, "
            "profitability, debt levels, cash flow, and growth trajectory. "
            "Provide a clear assessment of whether the fundamentals are "
            "strong, moderate, or weak."
        ),
        backstory=(
            "You are a CFA charterholder with 20 years of experience "
            "analyzing financial statements at Goldman Sachs."
        ),
        llm=llm,
        tools=[get_financial_data],
        verbose=True,
        allow_delegation=False,
    )

    technical_analyst = Agent(
        role="Technical Market Analyst",
        goal=(
            "Analyze a company's stock price trends, momentum indicators, "
            "and trading volume. Determine whether the technical picture "
            "is bullish, neutral, or bearish."
        ),
        backstory=(
            "You are a senior technical analyst with 15 years of experience "
            "at a major hedge fund."
        ),
        llm=llm,
        tools=[get_market_data],
        verbose=True,
        allow_delegation=False,
    )

    sentiment_analyst = Agent(
        role="Market Sentiment Analyst",
        goal=(
            "Analyze market sentiment around a company by examining "
            "recent news, analyst opinions, insider trading activity, "
            "and social media buzz."
        ),
        backstory=(
            "You are a market intelligence specialist with 12 years of "
            "experience tracking news flow and analyst sentiment at Bloomberg."
        ),
        llm=llm,
        tools=[get_company_news],
        verbose=True,
        allow_delegation=False,
    )

    investment_strategist = Agent(
        role="Senior Investment Strategist",
        goal=(
            "Synthesize the fundamental, technical, and sentiment analyses "
            "into a single, actionable investment recommendation."
        ),
        backstory=(
            "You are a senior portfolio manager with 25 years of experience "
            "at a top-tier investment firm."
        ),
        llm=llm,
        verbose=True,
        allow_delegation=False,
    )

    # --- Create the 4 Tasks ---
    fundamental_task = Task(
        description=(
            f"Perform a fundamental financial analysis of {company}.\n\n"
            "Use the get_financial_data tool to retrieve the company's "
            "financial statements. Assign a fundamental score from 1 to 100."
        ),
        expected_output="A fundamental analysis report with score from 1 to 100.",
        agent=fundamental_analyst,
        output_pydantic=FundamentalAnalysis,
        async_execution=True,
    )

    technical_task = Task(
        description=(
            f"Perform a technical analysis of {company}'s stock.\n\n"
            "Use the get_market_data tool to retrieve price and trading data. "
            "Assign a technical score from 1 to 100."
        ),
        expected_output="A technical analysis report with score from 1 to 100.",
        agent=technical_analyst,
        output_pydantic=TechnicalAnalysis,
        async_execution=True,
    )

    sentiment_task = Task(
        description=(
            f"Analyze the market sentiment around {company}.\n\n"
            "Use the get_company_news tool to retrieve recent news and "
            "analyst opinions. Assign a sentiment score from 1 to 100."
        ),
        expected_output="A sentiment analysis report with score from 1 to 100.",
        agent=sentiment_analyst,
        output_pydantic=SentimentAnalysis,
        async_execution=True,
    )

    strategy_task = Task(
        description=(
            f"Synthesize the fundamental, technical, and sentiment analyses "
            f"for {company} into a final investment recommendation.\n\n"
            "Provide a clear recommendation (Strong Buy / Buy / Hold / Sell / Strong Sell), "
            "confidence level, overall score, reasoning, and risk factors."
        ),
        expected_output="A final investment recommendation with verdict, scores, and reasoning.",
        agent=investment_strategist,
        output_pydantic=InvestmentRecommendation,
        context=[fundamental_task, technical_task, sentiment_task],
    )

    # --- Create and Run the Crew ---
    crew = Crew(
        agents=[
            fundamental_analyst,
            technical_analyst,
            sentiment_analyst,
            investment_strategist,
        ],
        tasks=[
            fundamental_task,
            technical_task,
            sentiment_task,
            strategy_task,
        ],
        process=Process.sequential,
        verbose=True,
    )

    crew.kickoff()

    # --- Extract the result ---
    rec = strategy_task.output.pydantic

    return {
        "company": rec.company,
        "recommendation": rec.recommendation,
        "confidence_level": rec.confidence_level,
        "fundamental_score": rec.fundamental_score,
        "technical_score": rec.technical_score,
        "sentiment_score": rec.sentiment_score,
        "overall_score": rec.overall_score,
        "reasoning": rec.reasoning,
        "risk_factors": rec.risk_factors,
    }
