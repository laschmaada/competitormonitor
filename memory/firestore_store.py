import os
from dotenv import load_dotenv
from google.cloud import firestore
from google.oauth2 import service_account
from datetime import datetime, timezone

load_dotenv()

class CompetitorMemoryStore:
    def __init__(self):
        import os
        from dotenv import load_dotenv
        load_dotenv()
        
        cred_path = os.getenv("GOOGLE_APPLICATION_CREDENTIALS")
        project_id = os.getenv("FIRESTORE_PROJECT_ID")
        
        if cred_path and os.path.exists(cred_path):
            from google.oauth2 import service_account
            credentials = service_account.Credentials.from_service_account_file(
                cred_path,
                scopes=["https://www.googleapis.com/auth/cloud-platform"]
            )
            self.db = firestore.Client(
                project=project_id,
                credentials=credentials
            )
            print("[Memory] Firestore connected via service account key")
        else:
            raise FileNotFoundError(
                f"firebase-credentials.json not found at: {cred_path}\n"
                "Download it from Firebase Console → Project Settings → Service Accounts"
            )
        
        self.collection_name = "competitor_snapshots"
        print(f"[Memory] Store ready — collection: {self.collection_name}")

    def save_snapshot(self, competitor_name: str, data: dict) -> str:
        """Saves a competitor snapshot to Firestore"""
        doc_ref = self.db.collection(self.collection_name).document()
        
        snapshot = {
            "competitor": competitor_name,
            "timestamp": datetime.now(timezone.utc),
            "blog_posts": data.get("blog_posts", []),
            "landing_page": data.get("landing_page", {}),
            "ads": data.get("ads", []),
            "messaging_themes": data.get("messaging_themes", [])
        }
        
        doc_ref.set(snapshot)
        print(f"Saved snapshot for {competitor_name}")
        return doc_ref.id

    def get_latest_snapshot(self, competitor_name: str):
        try:
            docs = (
                self.db.collection(self.collection_name)
                .where("competitor", "==", competitor_name)
                .stream()
            )

            all_docs = []
            for doc in docs:
                all_docs.append(doc.to_dict())

            if not all_docs:
                return None

            # Sort in Python instead of Firestore to avoid needing a composite index
            all_docs.sort(
                key=lambda x: x.get("timestamp", ""),
                reverse=True
            )

            return all_docs[0]

        except Exception as e:
            print(f"[Memory] Could not retrieve snapshot: {e}")
            return None

    def get_all_competitors(self) -> list:
        """Returns a list of unique competitor names that have snapshots stored"""
        docs = self.db.collection(self.collection_name).stream()
        competitors = set()
        for doc in docs:
            data = doc.to_dict()
            if "competitor" in data:
                competitors.add(data["competitor"])
        return list(competitors)

    def compute_diff(self, competitor_name: str, new_data: dict) -> dict:
        """Compares new_data against the latest stored snapshot"""
        old_snapshot = self.get_latest_snapshot(competitor_name)
        
        if not old_snapshot:
            return {
                "competitor": competitor_name,
                "is_first_run": True,
                "change_count": 0,
                "changes": {}
            }
        
        diff = {
            "competitor": competitor_name,
            "is_first_run": False,
            "change_count": 0,
            "new_blog_posts": [],
            "removed_blog_posts": [],
            "landing_page_changed": False,
            "ads_changed": False
        }
        
        # 1. Blog Posts Comparison (by title)
        old_blogs = {p.get("title") for p in old_snapshot.get("blog_posts", []) if p.get("title")}
        new_blogs = {p.get("title") for p in new_data.get("blog_posts", []) if p.get("title")}
        
        diff["new_blog_posts"] = list(new_blogs - old_blogs)
        diff["removed_blog_posts"] = list(old_blogs - new_blogs)
        
        # 2. Landing Page Comparison
        old_lp = old_snapshot.get("landing_page", {})
        new_lp = new_data.get("landing_page", {})
        
        old_h1 = old_lp.get("h1", "")
        new_h1 = new_lp.get("h1", "")
        old_meta = old_lp.get("meta_description", "")
        new_meta = new_lp.get("meta_description", "")
        
        if old_h1 != new_h1 or old_meta != new_meta:
            diff["landing_page_changed"] = True
            diff["old_h1"] = old_h1
            diff["new_h1"] = new_h1
            diff["old_meta"] = old_meta
            diff["new_meta"] = new_meta
            
        # 3. Ads Comparison (simple length check as requested)
        old_ads = old_snapshot.get("ads", [])
        new_ads = new_data.get("ads", [])
        if len(old_ads) != len(new_ads):
            diff["ads_changed"] = True
            
        # Calculate total change count
        changes = len(diff["new_blog_posts"]) + len(diff["removed_blog_posts"])
        if diff["landing_page_changed"]: changes += 1
        if diff["ads_changed"]: changes += 1
        
        diff["change_count"] = changes
        
        return diff

if __name__ == "__main__":
    # Create a CompetitorMemoryStore
    store = CompetitorMemoryStore()
    
    # Mock snapshot for TestCompetitor
    mock_data = {
        "blog_posts": [{"title": "Post 1"}, {"title": "Post 2"}],
        "landing_page": {"h1": "Welcome", "meta_description": "Best product"},
        "ads": ["Ad 1"],
        "messaging_themes": ["Fast", "Cheap"]
    }
    
    # Save mock snapshot
    doc_id = store.save_snapshot("TestCompetitor", mock_data)
    
    # Retrieve it back
    latest = store.get_latest_snapshot("TestCompetitor")
    print(f"Retrieved Snapshot: {latest}")
    
    if latest and latest["competitor"] == "TestCompetitor":
        print("Firestore connection working")
    else:
        print("Error: Could not retrieve verified snapshot")
