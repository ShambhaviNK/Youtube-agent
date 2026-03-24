"""
Trend Analyzer Agent – uses Google Trends (pytrends) for topic demand and comparison.
"""
from __future__ import annotations

from dataclasses import dataclass, field

from config import TRENDS_TIMEFRAME


@dataclass
class TrendKeywordResult:
    """Interest over time for a keyword (0–100 scale)."""
    keyword: str
    avg_interest: float
    max_interest: float
    trend_direction: str  # "rising", "stable", "declining"
    timeframe: str


@dataclass
class ComparisonResult:
    """Comparison of multiple keywords (relative demand)."""
    keywords: list[str]
    winner: str | None  # keyword with highest avg interest
    relative_scores: dict[str, float]  # keyword -> avg 0–100
    timeframe: str


@dataclass
class TrendReport:
    """Output of trend analysis."""
    channel_topic_keywords: list[str]
    interest_over_time: list[TrendKeywordResult] = field(default_factory=list)
    comparison: ComparisonResult | None = None
    related_queries: dict[str, list[tuple[str, str | int]]] = field(default_factory=dict)
    insights: list[str] = field(default_factory=list)
    error: str | None = None


class TrendAnalyzerAgent:
    """Fetches and analyzes Google Trends data for topic demand and comparisons."""

    def __init__(self, timeframe: str | None = None):
        self.timeframe = timeframe or TRENDS_TIMEFRAME

    def _get_trends_client(self):
        from pytrends.request import TrendReq
        return TrendReq(hl="en-US", tz=360)

    def extract_keywords_from_channel(self, channel_title: str, channel_description: str, video_titles: list[str]) -> list[str]:
        """
        Derive searchable topic keywords from channel name, description, and video titles.
        In production you could use NLP; here we use simple heuristics and common words.
        """
        import re
        text = " ".join([channel_title, channel_description] + (video_titles or [])[:20])
        text = text.lower()
        # Remove URLs and special chars
        text = re.sub(r"https?://\S+", "", text)
        text = re.sub(r"[^\w\s]", " ", text)
        words = text.split()
        stop = {"the", "and", "for", "with", "this", "that", "from", "how", "what", "your", "you", "can", "will", "are", "has", "have", "was", "were", "been", "being", "into", "more", "some", "about", "when", "which", "their", "there", "would", "could", "should", "video", "videos", "channel", "subscribe", "watch", "new", "like", "comment"}
        candidates = [w for w in words if len(w) > 2 and w not in stop]
        # Simple frequency; take top 5–8 unique
        from collections import Counter
        counted = Counter(candidates)
        return [k for k, _ in counted.most_common(8)]

    def interest_over_time(self, keywords: list[str], max_keywords: int = 5) -> list[TrendKeywordResult]:
        """Get average and max interest (0–100) for each keyword over the timeframe."""
        if not keywords:
            return []
        keywords = keywords[:max_keywords]
        try:
            pytrends = self._get_trends_client()
            pytrends.build_payload(keywords, timeframe=self.timeframe)
            df = pytrends.interest_over_time()
            if df is None or df.empty:
                return []
            if "isPartial" in df.columns:
                df = df.drop(columns=["isPartial"])
            results = []
            for kw in keywords:
                if kw not in df.columns:
                    continue
                series = df[kw]
                avg = float(series.mean())
                mx = float(series.max())
                # Simple trend: compare first vs second half
                mid = len(series) // 2
                first_half = series.iloc[:mid].mean()
                second_half = series.iloc[mid:].mean()
                if second_half > first_half * 1.1:
                    direction = "rising"
                elif second_half < first_half * 0.9:
                    direction = "declining"
                else:
                    direction = "stable"
                results.append(TrendKeywordResult(
                    keyword=kw,
                    avg_interest=round(avg, 2),
                    max_interest=round(mx, 2),
                    trend_direction=direction,
                    timeframe=self.timeframe,
                ))
            return results
        except Exception as e:
            return []

    def compare_keywords(self, keywords: list[str], max_keywords: int = 5) -> ComparisonResult | None:
        """Compare relative demand between keywords (0–100 scale)."""
        if not keywords or len(keywords) < 2:
            return None
        keywords = keywords[:max_keywords]
        try:
            pytrends = self._get_trends_client()
            pytrends.build_payload(keywords, timeframe=self.timeframe)
            df = pytrends.interest_over_time()
            if df is None or df.empty:
                return None
            if "isPartial" in df.columns:
                df = df.drop(columns=["isPartial"])
            scores = {}
            for kw in keywords:
                if kw in df.columns:
                    scores[kw] = round(float(df[kw].mean()), 2)
            winner = max(scores, key=scores.get) if scores else None
            return ComparisonResult(
                keywords=keywords,
                winner=winner,
                relative_scores=scores,
                timeframe=self.timeframe,
            )
        except Exception:
            return None

    def analyze(self, channel_title: str, channel_description: str, video_titles: list[str]) -> TrendReport:
        """Run full trend analysis: extract keywords, interest over time, and comparison."""
        keywords = self.extract_keywords_from_channel(channel_title, channel_description, video_titles)
        if not keywords:
            return TrendReport(
                channel_topic_keywords=[],
                insights=["Could not extract topic keywords for trend analysis."],
                error="No keywords extracted.",
            )
        interest = self.interest_over_time(keywords)
        comparison = self.compare_keywords(keywords) if len(keywords) >= 2 else None

        insights = []
        for r in interest:
            if r.trend_direction == "rising":
                insights.append(f"'{r.keyword}' is trending upward — consider more content in this area.")
            elif r.trend_direction == "declining":
                insights.append(f"'{r.keyword}' interest is declining — diversify or refresh angle.")
        if comparison and comparison.winner:
            insights.append(f"Among your topics, '{comparison.winner}' has the highest search demand — prioritize content around it.")

        return TrendReport(
            channel_topic_keywords=keywords,
            interest_over_time=interest,
            comparison=comparison,
            insights=insights,
        )
