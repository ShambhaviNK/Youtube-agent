"""
Strategy Agent – synthesizes YouTube data, engagement, and trends into a growth strategy.
"""
from __future__ import annotations

from dataclasses import dataclass, field

from .youtube_data_agent import ChannelData
from .engagement_agent import EngagementReport
from .trend_agent import TrendReport


@dataclass
class GrowthStrategy:
    """Structured growth strategy output."""
    summary: str
    content_recommendations: list[str] = field(default_factory=list)
    engagement_tactics: list[str] = field(default_factory=list)
    trend_aligned_actions: list[str] = field(default_factory=list)
    monetization_tips: list[str] = field(default_factory=list)
    priority_actions: list[str] = field(default_factory=list)
    error: str | None = None


class StrategyAgent:
    """Produces actionable growth strategy from all agent outputs."""

    def analyze(
        self,
        channel_data: ChannelData,
        engagement_report: EngagementReport,
        trend_report: TrendReport,
    ) -> GrowthStrategy:
        if channel_data.error:
            return GrowthStrategy(
                summary="Cannot generate strategy without channel data.",
                error=channel_data.error,
            )

        ch = channel_data
        eng = engagement_report
        tr = trend_report

        content_recs = []
        engagement_tactics = []
        trend_actions = []
        monetization = []
        priority = []

        # Subscriber tier
        subs = ch.subscriber_count
        if subs < 1000:
            content_recs.append("Focus on consistency: 1–2 uploads per week to build watch time and eligibility for the Partner Program.")
            priority.append("Reach 1,000 subscribers and 4,000 watch hours for monetization.")
        elif subs < 10000:
            content_recs.append("Double down on your best-performing formats; use playlists to increase session watch time.")
            engagement_tactics.append("Use community tab and end screens to drive subscriptions and next video.")
        else:
            content_recs.append("Experiment with new formats (shorts, livestreams) while keeping core content steady.")
            monetization.append("Diversify with memberships, Super Thanks, and brand deals if not already.")

        # Engagement-based
        if eng.metrics:
            if eng.metrics.avg_engagement_rate < 0.02 and ch.view_count > 5000:
                engagement_tactics.append("Add clear CTAs: ask for likes and comments in the first and last 30 seconds.")
            if eng.metrics.avg_comment_rate > 0.005:
                engagement_tactics.append("Reply to comments and pin a question to boost conversation — algorithm favors engagement.")
            if eng.top_by_engagement:
                content_recs.append("Replicate the style and topic of your highest-engagement videos in the next 3 uploads.")

        # Trend-based
        if tr.interest_over_time:
            rising = [r for r in tr.interest_over_time if r.trend_direction == "rising"]
            if rising:
                trend_actions.append(f"Create content around trending topics: {', '.join(r.keyword for r in rising[:3])}.")
            if tr.comparison and tr.comparison.winner:
                trend_actions.append(f"Prioritize content around '{tr.comparison.winner}' — it has the highest search demand in your niche.")

        # General
        if ch.video_count < 20:
            priority.append("Build a backlog of 20+ videos to improve discoverability and authority.")
        content_recs.append("Use specific, keyword-rich titles and descriptions to improve search and recommendations.")
        monetization.append("Consider offering paid YouTube Growth Reports ($5–10) to other creators once you have case studies.")

        summary_parts = [
            f"Channel '{ch.title}' has {ch.subscriber_count:,} subscribers and {ch.video_count} videos.",
        ]
        if eng.metrics:
            summary_parts.append(
                f"Average engagement rate is {eng.metrics.avg_engagement_rate:.2%}; "
                f"top content by views and engagement should guide future uploads."
            )
        if tr.insights:
            summary_parts.append("Trend data suggests aligning some content with rising search interest in your niche.")
        summary_parts.append("Focus on consistency, CTAs, and trend-aligned topics for fastest growth.")

        return GrowthStrategy(
            summary=" ".join(summary_parts),
            content_recommendations=content_recs,
            engagement_tactics=engagement_tactics,
            trend_aligned_actions=trend_actions,
            monetization_tips=monetization,
            priority_actions=priority,
        )
