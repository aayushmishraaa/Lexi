from typing import List, Dict, Optional
from config import settings
import requests


class ExaService:
    """Service for web search using Exa.ai - UOIONHHC"""
    
    def __init__(self):
        self.api_key = settings.exa_api_key
        self.base_url = "https://api.exa.ai"
    
    def search_legal_templates(self, query: str, num_results: int = 3) -> List[Dict]:
        """
        Search the web for legal document templates using Exa.ai
        """
        if not self.api_key:
            return []
        
        try:
            # Enhance query for better legal document results
            enhanced_query = f"{query} legal document template sample format"
            
            headers = {
                "Authorization": f"Bearer {self.api_key}",
                "Content-Type": "application/json"
            }
            
            payload = {
                "query": enhanced_query,
                "num_results": num_results,
                "type": "neural",
                "contents": {
                    "text": True
                }
            }
            
            response = requests.post(
                f"{self.base_url}/search",
                headers=headers,
                json=payload,
                timeout=30
            )
            
            if response.status_code == 200:
                data = response.json()
                results = []
                
                for result in data.get("results", []):
                    results.append({
                        "title": result.get("title", ""),
                        "url": result.get("url", ""),
                        "text": result.get("text", "")[:5000],  # Limit text length
                        "score": result.get("score", 0.0)
                    })
                
                return results
            else:
                print(f"Exa API error: {response.status_code} - {response.text}")
                return []
                
        except Exception as e:
            print(f"Error in exa search: {e}")
            return []
    
    def get_document_content(self, url: str) -> Optional[str]:
        """
        Fetch full content from a URL using Exa.ai
        """
        if not self.api_key:
            return None
        
        try:
            headers = {
                "Authorization": f"Bearer {self.api_key}",
                "Content-Type": "application/json"
            }
            
            payload = {
                "ids": [url],
                "contents": {
                    "text": True
                }
            }
            
            response = requests.post(
                f"{self.base_url}/contents",
                headers=headers,
                json=payload,
                timeout=30
            )
            
            if response.status_code == 200:
                data = response.json()
                if data.get("results"):
                    return data["results"][0].get("text", "")
            
            return None
            
        except Exception as e:
            print(f"Error fetching document content: {e}")
            return None
