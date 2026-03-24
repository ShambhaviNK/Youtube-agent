# Multi-Agent YouTube Growth Analyzer

Analyze any YouTube channel’s performance, identify trends, and get a structured growth strategy. Built with **YouTube Data API v3** and **Google Trends (pytrends)** — no scraping, stable and reliable.

## What it does

- **Input:** YouTube channel URL (e.g. `https://www.youtube.com/@Handle`) or channel ID  
- **Output:** Performance analysis, engagement metrics, trend demand, and actionable growth strategy

## Agents

| Agent | Role |
|-------|------|
| **YouTube Data Agent** | Fetches channel info, recent videos, views, likes, comments via YouTube Data API v3 |
| **Engagement Analyzer Agent** | Computes engagement rates, top videos by views/engagement, insights |
| **Trend Analyzer Agent** | Uses Google Trends (pytrends) for topic demand and keyword comparison |
| **Strategy Agent** | Synthesizes everything into content, engagement, and monetization recommendations |

## Setup

1. **Clone / open this project**

2. **Create a virtual environment (recommended)**
   ```bash
   python3 -m venv venv
   source venv/bin/activate   # Windows: venv\Scripts\activate
   ```

3. **Install dependencies**
   ```bash
   pip install -r requirements.txt
   ```

4. **YouTube Data API key**
   - Go to [Google Cloud Console](https://console.cloud.google.com/apis/credentials)
   - Create or select a project → Enable **YouTube Data API v3**
   - Create an **API key** (no OAuth needed for public channel data)
   - Copy the key into a `.env` file:
   ```bash
   cp .env.example .env
   # Edit .env and set:
   YOUTUBE_API_KEY=your_api_key_here
   ```

5. **Optional env vars**
   - `MAX_VIDEOS_TO_FETCH` — max recent videos to analyze (default: 50)
   - `TRENDS_TIMEFRAME` — pytrends window, e.g. `today 12-m` (default)

## Run

### Streamlit UI (recommended for demo)

```bash
streamlit run app.py
```

Open the URL shown, paste a channel URL or @handle, and click **Run analysis**. Download the report as Markdown.

### CLI

```bash
python main.py "https://www.youtube.com/@ChannelHandle"
# or
python main.py "UCxxxxxxxxxxxxxxxxxxxxxxxxx"
```

### Use as a library

```python
from orchestrator import run_analysis, run_and_report

# Full pipeline, get all outputs
channel_data, engagement_report, trend_report, strategy = run_analysis(
    "https://www.youtube.com/@MrBeast"
)

# Or get a ready-made report
report_md = run_and_report("https://www.youtube.com/@MrBeast", output_format="markdown")
report_dict = run_and_report("https://www.youtube.com/@MrBeast", output_format="dict")
```

## APIs used

- **YouTube Data API v3** — [docs](https://developers.google.com/youtube/v3) — channel + videos + statistics  
- **Google Trends** via **pytrends** — trend comparison and topic demand (unofficial API)

## Monetization

Aim for **$5–10 per report** for creators and agencies. Offer as a one-off report or subscription; the structured output (Markdown + dict) is easy to deliver and white-label.

## Project structure

```
.
├── app.py                 # Streamlit demo UI
├── main.py                # CLI entry point
├── config.py              # Env and config
├── orchestrator.py        # Runs all agents and builds report
├── report.py              # Markdown + dict report generation
├── agents/
│   ├── youtube_data_agent.py   # YouTube Data API
│   ├── engagement_agent.py    # Engagement metrics
│   ├── trend_agent.py         # pytrends
│   └── strategy_agent.py      # Growth strategy
├── requirements.txt
├── .env.example
└── README.md
```

## License

Use and modify as you like. Ensure you comply with [YouTube API Terms of Service](https://developers.google.com/youtube/terms) and Google Trends usage.
