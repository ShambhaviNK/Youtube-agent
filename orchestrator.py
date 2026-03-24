"""
Orchestrator – runs all agents in sequence and produces the final report.
"""
from __future__ import annotations

from agents.youtube_data_agent import YouTubeDataAgent, ChannelData
from agents.engagement_agent import EngagementAnalyzerAgent, EngagementReport
from agents.trend_agent import TrendAnalyzerAgent, TrendReport
from agents.strategy_agent import StrategyAgent, GrowthStrategy
from report import build_report_dict, build_report_markdown


def run_analysis(
    channel_url_or_id: str,
    youtube_api_key: str | None = None,
    trends_timeframe: str | None = None,
) -> tuple[ChannelData, EngagementReport, TrendReport, GrowthStrategy]:
    """
    Run the full multi-agent pipeline.
    Returns (channel_data, engagement_report, trend_report, strategy).
    """
    # 1. YouTube Data Agent
    yt_agent = YouTubeDataAgent(api_key=youtube_api_key)
    channel_data = yt_agent.fetch_channel_data(channel_url_or_id)

    # 2. Engagement Analyzer Agent
    engagement_agent = EngagementAnalyzerAgent()
    engagement_report = engagement_agent.analyze(channel_data)

    # 3. Trend Analyzer Agent (needs channel title, description, video titles)
    video_titles = [v.title for v in channel_data.videos] if channel_data.videos else []
    trend_agent = TrendAnalyzerAgent(timeframe=trends_timeframe)
    trend_report = trend_agent.analyze(
        channel_title=channel_data.title,
        channel_description=channel_data.description or "",
        video_titles=video_titles,
    )

    # 4. Strategy Agent
    strategy_agent = StrategyAgent()
    strategy = strategy_agent.analyze(channel_data, engagement_report, trend_report)

    return channel_data, engagement_report, trend_report, strategy


def run_and_report(
    channel_url_or_id: str,
    youtube_api_key: str | None = None,
    trends_timeframe: str | None = None,
    output_format: str = "markdown",
) -> str | dict:
    """
    Run analysis and return report as markdown string or dict.
    output_format: "markdown" | "dict"
    """
    channel_data, engagement_report, trend_report, strategy = run_analysis(
        channel_url_or_id,
        youtube_api_key=youtube_api_key,
        trends_timeframe=trends_timeframe,
    )
    if output_format == "dict":
        return build_report_dict(channel_data, engagement_report, trend_report, strategy)
    return build_report_markdown(channel_data, engagement_report, trend_report, strategy)
