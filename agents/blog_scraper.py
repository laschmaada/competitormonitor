import json
import google.generativeai as genai
from config import GEMINI_API_KEY, GEMINI_MODEL
from tools.scraper import get_blog_posts

class BlogScraperAgent:
    def __init__(self):
        genai.configure(api_key=GEMINI_API_KEY)
        self.model = genai.GenerativeModel(GEMINI_MODEL)

    def run(self, competitor_name: str, blog_url: str):
        print(f"[BlogScraper] Starting analysis for {competitor_name}...")
        try:
            # 1. Get blog posts
            posts_found = get_blog_posts(blog_url)
            
            # 2. Prepare context for Gemini
            posts_text = "\n---\n".join([
                f"Title: {p.get('title')}\nSummary: {p.get('summary')}" 
                for p in posts_found
            ])
            
            # 3. Analyze with Gemini
            prompt = f"""
            Analyze the following blog posts for the competitor '{competitor_name}'.
            
            POSTS:
            {posts_text}
            
            Extract the following information in JSON format:
            - topics: list of topics they are writing about
            - content_frequency: estimated posts per month based on what was found
            - messaging_themes: recurring themes or narratives across posts
            - keyword_focus: what keywords they seem to be targeting
            
            Return ONLY a valid JSON object.
            """
            
            response = self.model.generate_content(prompt)
            clean_response = response.text.replace("```json", "").replace("```", "").strip()
            analysis = json.loads(clean_response)
            
            print(f"[BlogScraper] Finished analysis for {competitor_name}.")
            return {
                "competitor_name": competitor_name,
                "posts_found": posts_found,
                "analysis": analysis
            }
            
        except Exception as e:
            print(f"[BlogScraper] Error: {str(e)}")
            return {
                "competitor_name": competitor_name,
                "error": "scraping failed"
            }

if __name__ == "__main__":
    agent = BlogScraperAgent()
