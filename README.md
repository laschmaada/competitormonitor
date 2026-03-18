# Competitor Intelligence Monitor

An agentic, parallelized tracking system that monitors competitors' ads, blog posts, and landing pages using AI analysis and persistent Firestore memory.

## Features
- **Parallel Scraping Agents**: Monitors websites, identifies articles, and checks for ads concurrently using a Python ThreadPool.
- **Smart Diffs**: Persists a snapshot per competitor in Google Firestore and dynamically computes the true differential of what changed since the last check.
- **AI Strategy Analysis**: Uses Google Gemini to translate raw diff data into strategic summaries, urgency ratings, and actionable marketing recommendations.
- **Streamlit Dashboard**: A premium, dark-themed UI to manage competitors, trigger the live monitor, and review historical JSON reports.

## Prerequisites
- Python 3.10+
- Google Cloud Service Account (Firebase credentials)
- Gemini API Key

## Setup
1. Clone the repository
2. Install dependencies:
   ```bash
   pip install -r requirements.txt
   ```
3. Set up the `.env` file:
   ```env
   GEMINI_API_KEY=your_gemini_key
   SERPAPI_KEY=your_serpapi_key
   FIRESTORE_PROJECT_ID=your_firestore_project_id
   GOOGLE_APPLICATION_CREDENTIALS=firebase-credentials.json
   ```
4. Add your Firebase service account JSON key to the project root and name it `firebase-credentials.json`.

## Usage
Start the Streamlit dashboard:
```bash
streamlit run app.py
```
Navigate to the provided localhost URL to add competitors and start tracking.
