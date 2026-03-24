"""
Streamlit demo UI for the Multi-Agent YouTube Growth Analyzer.
Run: streamlit run app.py
"""
import streamlit as st
from config import YOUTUBE_API_KEY, TRENDS_TIMEFRAME
from orchestrator import run_analysis
from report import build_report_markdown, build_report_dict

st.set_page_config(
    page_title="YouTube Growth Analyzer",
    page_icon="📈",
    layout="wide",
)

# Custom CSS for a polished, non-generic look
st.markdown("""
<style>
    @import url('https://fonts.googleapis.com/css2?family=DM+Sans:wght@400;500;600;700&display=swap');
    html, body, [class*="css"] { font-family: 'DM Sans', sans-serif; }
    .main .block-container { padding-top: 2rem; max-width: 900px; }
    h1 { color: #0f0f0f; font-weight: 700; letter-spacing: -0.02em; }
    .stButton > button {
        background: linear-gradient(135deg, #ff0000 0%, #cc0000 100%);
        color: white;
        font-weight: 600;
        border: none;
        border-radius: 8px;
        padding: 0.6rem 1.5rem;
        transition: transform 0.15s, box-shadow 0.15s;
    }
    .stButton > button:hover {
        transform: translateY(-1px);
        box-shadow: 0 4px 14px rgba(255,0,0,0.35);
    }
    .metric-card {
        background: linear-gradient(145deg, #f8f9fa 0%, #e9ecef 100%);
        border-radius: 12px;
        padding: 1rem 1.25rem;
        margin: 0.5rem 0;
        border-left: 4px solid #ff0000;
    }
    .report-box {
        background: #fafafa;
        border-radius: 12px;
        padding: 1.5rem;
        border: 1px solid #eee;
        white-space: pre-wrap;
        font-size: 0.9rem;
        line-height: 1.6;
    }
    div[data-testid="stExpander"] { border-radius: 8px; border: 1px solid #eee; }
</style>
""", unsafe_allow_html=True)

st.title("📈 Multi-Agent YouTube Growth Analyzer")
st.markdown("Analyze performance, identify trends, and get a data-driven growth strategy. No scraping — powered by **YouTube Data API** and **Google Trends**.")

if not YOUTUBE_API_KEY:
    st.error("**Missing API key.** Add `YOUTUBE_API_KEY` to a `.env` file in this folder (see `.env.example`). Get a key from [Google Cloud Console](https://console.cloud.google.com/apis/credentials) with YouTube Data API v3 enabled.")
    st.stop()

channel_input = st.text_input(
    "YouTube channel URL or @handle",
    placeholder="https://www.youtube.com/@ChannelName or @ChannelName or UCxxxx...",
    help="Paste channel URL, @handle, or channel ID.",
)

run_clicked = st.button("Run analysis")

if run_clicked and channel_input.strip():
    with st.spinner("Running agents: YouTube Data → Engagement → Trends → Strategy..."):
        try:
            channel_data, engagement_report, trend_report, strategy = run_analysis(
                channel_input.strip(),
                trends_timeframe=TRENDS_TIMEFRAME,
            )
        except Exception as e:
            st.exception(e)
            st.stop()

    if channel_data.error:
        st.warning(channel_data.error)
    else:
        st.success(f"**{channel_data.title}** — analysis complete.")

        # Key metrics
        m1, m2, m3, m4 = st.columns(4)
        m1.metric("Subscribers", f"{channel_data.subscriber_count:,}")
        m2.metric("Videos", channel_data.video_count)
        m3.metric("Total views", f"{channel_data.view_count:,}")
        if engagement_report.metrics:
            m4.metric("Avg engagement rate", f"{engagement_report.metrics.avg_engagement_rate:.2%}")
        else:
            m4.metric("Videos analyzed", len(channel_data.videos))

        # Strategy summary
        st.subheader("Growth strategy summary")
        st.markdown(strategy.summary)

        # Full report in expander
        report_md = build_report_markdown(channel_data, engagement_report, trend_report, strategy)
        with st.expander("Full report (Markdown)", expanded=True):
            st.markdown(report_md)

        # Download button with real data
        st.download_button(
            "Download full report (Markdown)",
            data=report_md,
            file_name="youtube_growth_report.md",
            mime="text/markdown",
            key="download_report",
        )

elif run_clicked and not channel_input.strip():
    st.info("Enter a channel URL or @handle first.")

st.caption("Uses YouTube Data API v3 and pytrends (Google Trends). Built for creators and agencies — monetize with $5–10 per report.")
