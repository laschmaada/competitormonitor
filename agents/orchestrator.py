import concurrent.futures
from agents.ads_scraper import AdsScraperAgent
from agents.blog_scraper import BlogScraperAgent
from agents.landing_page_scraper import LandingPageScraperAgent
from agents.diff_agent import DiffAgent
from memory.firestore_store import CompetitorMemoryStore

class OrchestratorAgent:
    def __init__(self):
        self.ads_agent = AdsScraperAgent()
        self.blog_agent = BlogScraperAgent()
        self.lp_agent = LandingPageScraperAgent()
        self.diff_agent = DiffAgent()
        self.memory = CompetitorMemoryStore()

    def run(self, competitors: list):
        print(f"[Orchestrator] Starting parallel processing for {len(competitors)} competitors...")
        final_results = []

        with concurrent.futures.ThreadPoolExecutor(max_workers=6) as executor:
            for competitor in competitors:
                name = competitor["name"]
                website = competitor["website"]
                blog_url = competitor["blog"]
                landing_page_url = competitor["landing_page"]

                print(f"[Orchestrator] Submitting tasks for {name}...")
                
                # Submit scraper tasks in parallel
                future_ads = executor.submit(self.ads_agent.run, name, website)
                future_blog = executor.submit(self.blog_agent.run, name, blog_url)
                future_lp = executor.submit(self.lp_agent.run, name, landing_page_url)

                # Wait for all scrapers for THIS competitor to finish
                results = concurrent.futures.wait([future_ads, future_blog, future_lp])
                
                ads_res = future_ads.result()
                blog_res = future_blog.result()
                lp_res = future_lp.result()

                # Combine into one snapshot
                combined_data = {
                    "blog_posts": blog_res.get("posts_found", []),
                    "landing_page": lp_res.get("page_data", {}),
                    "ads": ads_res.get("raw_ads", []),
                    "messaging_themes": blog_res.get("analysis", {}).get("messaging_themes", [])
                }

                # Memory operations: Compute diff and Save
                diff = self.memory.compute_diff(name, combined_data)
                self.memory.save_snapshot(name, combined_data)

                # Analyze the diff
                diff_analysis = self.diff_agent.run(name, combined_data, diff)

                # Compile final output for this competitor
                comp_summary = {
                    "competitor_name": name,
                    "ads_analysis": ads_res.get("analysis", {}),
                    "blog_analysis": blog_res.get("analysis", {}),
                    "landing_page_analysis": lp_res.get("analysis", {}),
                    "diff_summary": diff_analysis.get("full_summary", ""),
                    "headline_change": diff_analysis.get("headline_change", ""),
                    "recommended_action": diff_analysis.get("recommended_action", ""),
                    "urgency": diff_analysis.get("urgency", "low")
                }
                
                final_results.append(comp_summary)
                print(f"[Orchestrator] Completed monitoring for {name}.")

        # Sort by urgency (high first)
        urgency_map = {"high": 3, "medium": 2, "low": 1}
        final_results.sort(key=lambda x: urgency_map.get(x["urgency"], 0), reverse=True)

        print("[Orchestrator] All tasks complete.")
        return final_results

if __name__ == "__main__":
    orchestrator = OrchestratorAgent()
