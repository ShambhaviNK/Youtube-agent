"""
Engagement Analyzer Agent – computes engagement metrics and identifies patterns
from channel and video data.
"""
from __future__ import annotations

from dataclasses import dataclass, field

from .youtube_data_agent import ChannelData, VideoStats


@dataclass
class EngagementMetrics:
    """Aggregated engagement metrics for the channel."""
    avg_views_per_video: float
    avg_likes_per_video: float
    avg_comments_per_video: float
    avg_engagement_rate: float  # (likes + comments) / views
    avg_like_rate: float
    avg_comment_rate: float
    total_views_analyzed: int
    total_likes_analyzed: int
    total_comments_analyzed: int
    videos_analyzed: int


@dataclass
class TopVideo:
    """A top-performing video by a given metric."""
    video_id: str
    title: str
    metric_name: str
    metric_value: float
    views: int
    likes: int
    comments: int
    engagement_rate: float


@dataclass
class EngagementReport:
    """Full engagement analysis output."""
    metrics: EngagementMetrics | None
    top_by_views: list[TopVideo] = field(default_factory=list)
    top_by_engagement: list[TopVideo] = field(default_factory=list)
    top_by_likes: list[TopVideo] = field(default_factory=list)
    insights: list[str] = field(default_factory=list)
    error: str | None = None


class EngagementAnalyzerAgent:
    """Analyzes engagement from YouTube Data Agent output."""

    def analyze(self, channel_data: ChannelData) -> EngagementReport:
        if channel_data.error:
            return EngagementReport(
                metrics=None,
                error=channel_data.error,
            )
        videos = channel_data.videos
        if not videos:
            return EngagementReport(
                metrics=None,
                insights=["No video data available for engagement analysis."],
                error="No videos to analyze.",
            )

        total_views = sum(v.views for v in videos)
        total_likes = sum(v.likes for v in videos)
        total_comments = sum(v.comments for v in videos)
        n = len(videos)

        avg_views = total_views / n if n else 0
        avg_likes = total_likes / n if n else 0
        avg_comments = total_comments / n if n else 0

        # Engagement rate = (likes + comments) / views (avoid div by zero)
        engagement_rates = []
        like_rates = []
        comment_rates = []
        for v in videos:
            if v.views > 0:
                er = (v.likes + v.comments) / v.views
                engagement_rates.append(er)
                like_rates.append(v.likes / v.views)
                comment_rates.append(v.comments / v.views)

        avg_er = sum(engagement_rates) / len(engagement_rates) if engagement_rates else 0
        avg_lr = sum(like_rates) / len(like_rates) if like_rates else 0
        avg_cr = sum(comment_rates) / len(comment_rates) if comment_rates else 0

        metrics = EngagementMetrics(
            avg_views_per_video=round(avg_views, 2),
            avg_likes_per_video=round(avg_likes, 2),
            avg_comments_per_video=round(avg_comments, 2),
            avg_engagement_rate=round(avg_er, 6),
            avg_like_rate=round(avg_lr, 6),
            avg_comment_rate=round(avg_cr, 6),
            total_views_analyzed=total_views,
            total_likes_analyzed=total_likes,
            total_comments_analyzed=total_comments,
            videos_analyzed=n,
        )

        def er(v: VideoStats) -> float:
            return (v.likes + v.comments) / v.views if v.views else 0

        sorted_views = sorted(videos, key=lambda v: v.views, reverse=True)[:5]
        sorted_engagement = sorted(videos, key=er, reverse=True)[:5]
        sorted_likes = sorted(videos, key=lambda v: v.likes, reverse=True)[:5]

        def to_top(v: VideoStats, metric_name: str, value: float) -> TopVideo:
            return TopVideo(
                video_id=v.video_id,
                title=v.title[:60] + ("..." if len(v.title) > 60 else ""),
                metric_name=metric_name,
                metric_value=value,
                views=v.views,
                likes=v.likes,
                comments=v.comments,
                engagement_rate=er(v),
            )

        top_by_views = [to_top(v, "views", v.views) for v in sorted_views]
        top_by_engagement = [to_top(v, "engagement_rate", er(v)) for v in sorted_engagement]
        top_by_likes = [to_top(v, "likes", v.likes) for v in sorted_likes]

        insights = []
        if avg_er > 0.05:
            insights.append("High engagement rate (likes+comments/views) — audience is highly engaged.")
        elif avg_er < 0.01 and total_views > 1000:
            insights.append("Low engagement rate — consider stronger CTAs and community posts.")
        if avg_views > 10000 and n >= 5:
            insights.append("Strong average views per video — content resonates with audience.")
        if top_by_views and top_by_views[0].views > 2 * avg_views:
            insights.append("Some videos significantly outperform average — analyze what made them successful.")
        if metrics.avg_comment_rate > metrics.avg_like_rate and metrics.avg_comments_per_video > 10:
            insights.append("Comments are relatively high — community discussion is active; consider pinning and replying.")

        return EngagementReport(
            metrics=metrics,
            top_by_views=top_by_views,
            top_by_engagement=top_by_engagement,
            top_by_likes=top_by_likes,
            insights=insights,
        )
