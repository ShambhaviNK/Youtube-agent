"""
Structured report generation for the YouTube Growth Analyzer.
Produces a clean, shareable output (markdown + dict) for creators/agencies.
"""
from dataclasses import asdict
from typing import Any

from agents.youtube_data_agent import ChannelData, VideoStats
from agents.engagement_agent import EngagementReport, EngagementMetrics, TopVideo
from agents.trend_agent import TrendReport, TrendKeywordResult, ComparisonResult
from agents.strategy_agent import GrowthStrategy


def _safe_dict(obj: Any) -> Any:
    """Convert dataclasses to dict, leave primitives as-is."""
    if hasattr(obj, "__dataclass_fields__"):
        return {k: _safe_dict(v) for k, v in asdict(obj).items()}
    if isinstance(obj, list):
        return [_safe_dict(x) for x in obj]
    if isinstance(obj, dict):
        return {k: _safe_dict(v) for k, v in obj.items()}
    return obj


def build_report_dict(
    channel_data: ChannelData,
    engagement_report: EngagementReport,
    trend_report: TrendReport,
    strategy: GrowthStrategy,
) -> dict[str, Any]:
    """Build a JSON-serializable report for API or export."""
    return {
        "channel": {
            "channel_id": channel_data.channel_id,
            "title": channel_data.title,
            "description": channel_data.description[:500] + "..." if len(channel_data.description) > 500 else channel_data.description,
            "subscriber_count": channel_data.subscriber_count,
            "video_count": channel_data.video_count,
            "view_count": channel_data.view_count,
            "custom_url": channel_data.custom_url,
            "videos_analyzed": len(channel_data.videos),
            "error": channel_data.error,
        },
        "engagement": {
            "metrics": _safe_dict(engagement_report.metrics) if engagement_report.metrics else None,
            "top_by_views": _safe_dict(engagement_report.top_by_views),
            "top_by_engagement": _safe_dict(engagement_report.top_by_engagement),
            "top_by_likes": _safe_dict(engagement_report.top_by_likes),
            "insights": engagement_report.insights,
            "error": engagement_report.error,
        },
        "trends": {
            "channel_topic_keywords": trend_report.channel_topic_keywords,
            "interest_over_time": _safe_dict(trend_report.interest_over_time),
            "comparison": _safe_dict(trend_report.comparison) if trend_report.comparison else None,
            "insights": trend_report.insights,
            "error": trend_report.error,
        },
        "strategy": {
            "summary": strategy.summary,
            "content_recommendations": strategy.content_recommendations,
            "engagement_tactics": strategy.engagement_tactics,
            "trend_aligned_actions": strategy.trend_aligned_actions,
            "monetization_tips": strategy.monetization_tips,
            "priority_actions": strategy.priority_actions,
            "error": strategy.error,
        },
    }


def build_report_markdown(
    channel_data: ChannelData,
    engagement_report: EngagementReport,
    trend_report: TrendReport,
    strategy: GrowthStrategy,
) -> str:
    """Build a human-readable markdown report."""
    lines = [
        "# YouTube Growth Analysis Report",
        "",
        f"## Channel: {channel_data.title}",
        "",
    ]
    if channel_data.error:
        lines.append(f"⚠️ **Error:** {channel_data.error}")
        return "\n".join(lines)

    lines.extend([
        f"- **Subscribers:** {channel_data.subscriber_count:,}",
        f"- **Total videos:** {channel_data.video_count}",
        f"- **Total views:** {channel_data.view_count:,}",
        f"- **Videos analyzed:** {len(channel_data.videos)}",
        "",
    ])

    # Engagement
    lines.append("## Engagement Analysis")
    lines.append("")
    if engagement_report.error:
        lines.append(f"⚠️ {engagement_report.error}")
    elif engagement_report.metrics:
        m = engagement_report.metrics
        lines.extend([
            f"- **Avg views/video:** {m.avg_views_per_video:,.0f}",
            f"- **Avg likes/video:** {m.avg_likes_per_video:,.0f}",
            f"- **Avg comments/video:** {m.avg_comments_per_video:,.0f}",
            f"- **Avg engagement rate:** {m.avg_engagement_rate:.2%}",
            "",
        ])
        if engagement_report.insights:
            lines.append("**Insights:**")
            for i in engagement_report.insights:
                lines.append(f"- {i}")
            lines.append("")
        if engagement_report.top_by_views:
            lines.append("**Top videos by views:**")
            for t in engagement_report.top_by_views[:5]:
                lines.append(f"- {t.title}: {t.views:,} views")
            lines.append("")
    else:
        lines.append("No engagement data.")
        lines.append("")

    # Trends
    lines.append("## Trend Analysis")
    lines.append("")
    if trend_report.channel_topic_keywords:
        lines.append(f"**Topic keywords:** {', '.join(trend_report.channel_topic_keywords)}")
        lines.append("")
    if trend_report.interest_over_time:
        lines.append("**Interest over time (0–100):**")
        for r in trend_report.interest_over_time:
            lines.append(f"- {r.keyword}: avg {r.avg_interest:.1f}, max {r.max_interest:.1f} ({r.trend_direction})")
        lines.append("")
    if trend_report.comparison:
        c = trend_report.comparison
        lines.append(f"**Relative demand winner:** {c.winner}")
        lines.append("")
    if trend_report.insights:
        lines.append("**Trend insights:**")
        for i in trend_report.insights:
            lines.append(f"- {i}")
        lines.append("")
    if trend_report.error:
        lines.append(f"⚠️ {trend_report.error}")
        lines.append("")

    # Strategy
    lines.append("## Growth Strategy")
    lines.append("")
    lines.append(strategy.summary)
    lines.append("")
    if strategy.content_recommendations:
        lines.append("### Content recommendations")
        for r in strategy.content_recommendations:
            lines.append(f"- {r}")
        lines.append("")
    if strategy.engagement_tactics:
        lines.append("### Engagement tactics")
        for t in strategy.engagement_tactics:
            lines.append(f"- {t}")
        lines.append("")
    if strategy.trend_aligned_actions:
        lines.append("### Trend-aligned actions")
        for a in strategy.trend_aligned_actions:
            lines.append(f"- {a}")
        lines.append("")
    if strategy.monetization_tips:
        lines.append("### Monetization tips")
        for m in strategy.monetization_tips:
            lines.append(f"- {m}")
        lines.append("")
    if strategy.priority_actions:
        lines.append("### Priority actions")
        for p in strategy.priority_actions:
            lines.append(f"- {p}")
        lines.append("")

    return "\n".join(lines)
