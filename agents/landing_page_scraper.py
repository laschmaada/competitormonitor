import json
import google.generativeai as genai
from config import GEMINI_API_KEY, GEMINI_MODEL
from tools.scraper import scrape_page

class LandingPageScraperAgent:
    def __init__(self):
        genai.configure(api_key=GEMINI_API_KEY)
        self.model = genai.GenerativeModel(GEMINI_MODEL)

    def run(self, competitor_name: str, url: str):
        print(f"[LandingPageScraper] Starting analysis for {competitor_name}...")
        try:
            # 1. Scrape the page
            page_data = scrape_page(url)
            
            # 2. Analyze with Gemini
            prompt = f"""
            Analyze the following landing page content for the competitor '{competitor_name}'.
            
            PAGE CONTENT:
            H1: {page_data.get('h1', 'N/A')}
            H2s: {', '.join(page_data.get('h2s', []))}
            Text Snippet: {page_data.get('text', '')[:2000]}
            
            Extract the following information in JSON format:
            - headline: main value proposition (H1)
            - sub_headlines: key H2 messages
            - cta_text: what the main call to action says
            - positioning: how they position themselves (premium/budget/specialist etc)
            - trust_signals: testimonials, certifications, client logos mentioned
            - pain_points_addressed: what customer problems they highlight
            
            Return ONLY a valid JSON object.
            """
            
            response = self.model.generate_content(prompt)
            clean_response = response.text.replace("```json", "").replace("```", "").strip()
            analysis = json.loads(clean_response)
            
            print(f"[LandingPageScraper] Finished analysis for {competitor_name}.")
            return {
                "competitor_name": competitor_name,
                "page_data": page_data,
                "analysis": analysis
            }
            
        except Exception as e:
            print(f"[LandingPageScraper] Error: {str(e)}")
            return {
                "competitor_name": competitor_name,
                "error": "scraping failed"
            }

if __name__ == "__main__":
    agent = LandingPageScraperAgent()
