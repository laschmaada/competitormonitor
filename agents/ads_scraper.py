import json
import google.generativeai as genai
from config import GEMINI_API_KEY, GEMINI_MODEL
from tools.scraper import search_competitor_ads, scrape_page

class AdsScraperAgent:
    def __init__(self):
        genai.configure(api_key=GEMINI_API_KEY)
        self.model = genai.GenerativeModel(GEMINI_MODEL)

    def run(self, competitor_name: str, website: str):
        print(f"[AdsScraper] Starting analysis for {competitor_name}...")
        try:
            # 1. Search for ads using the tool
            raw_ads = search_competitor_ads(competitor_name)
            
            # 2. Scrape website for additional promotional content
            page_data = scrape_page(website)
            promo_content = page_data.get("text", "")
            
            # 3. Analyze with Gemini
            prompt = f"""
            Analyze the following advertising and promotional data for the competitor '{competitor_name}'.
            
            ADS DATA:
            {json.dumps(raw_ads, indent=2)}
            
            WEBSITE PROMO CONTENT:
            {promo_content[:2000]} # Limit to first 2000 chars for context
            
            Extract the following information in JSON format:
            - main_message: the core value proposition being advertised
            - offers: list of any promotions or deals mentioned
            - target_audience: who the ads seem to be targeting
            - tone: aggressive/friendly/professional/fear-based etc
            
            Return ONLY a valid JSON object.
            """
            
            response = self.model.generate_content(prompt)
            # Remove markdown code blocks if present
            clean_response = response.text.replace("```json", "").replace("```", "").strip()
            analysis = json.loads(clean_response)
            
            print(f"[AdsScraper] Finished analysis for {competitor_name}.")
            return {
                "competitor_name": competitor_name,
                "raw_ads": raw_ads,
                "analysis": analysis
            }
            
        except Exception as e:
            print(f"[AdsScraper] Error: {str(e)}")
            return {
                "competitor_name": competitor_name,
                "error": "scraping failed"
            }

if __name__ == "__main__":
    agent = AdsScraperAgent()
    # Test call
    # result = agent.run("ExampleComp", "https://example.com")
    # print(result)
