import requests
import json
import os
from typing import Optional
from dotenv import load_dotenv
import asyncio
import httpx

# Load environment variables from .env file
load_dotenv()

class PerplexityAI:
    def __init__(self, api_key: Optional[str] = None):
        """
        Initialize Perplexity AI client
        Get your API key from: https://www.perplexity.ai/settings/api
        """
        self.api_key = api_key or os.getenv('PERPLEXITY_API_KEY')
        self.base_url = "https://api.perplexity.ai/chat/completions"
        self.headers = {
            "Authorization": f"Bearer {self.api_key}",
            "Content-Type": "application/json"
        }
        
    def query(self, question: str, context: str = "", model: str = "sonar", user_name: str = None) -> str:
        """
        Query Perplexity AI with a question
        
        Args:
            question: The question to ask
            context: Additional context for personalization
            model: The model to use (default: sonar)
            user_name: The authenticated user's name
        
        Returns:
            The AI response as a string
        """
        if not self.api_key:
            return "Perplexity API key not configured. Please set PERPLEXITY_API_KEY environment variable."
        
        try:
            # Combine context with question for personalization
            full_prompt = f"{context}\n\nQuestion: {question}" if context else question
            
            payload = {
                "model": model,
                "messages": [
                    {
                        "role": "system",
                        "content": f"You are JARVIS, an intelligent AI assistant. Address the user as {user_name or 'User'}. Provide helpful, accurate, and concise responses. Use real-time information when available."
                    },
                    {
                        "role": "user",
                        "content": full_prompt
                    }
                ],
                "max_tokens": 1000,
                "temperature": 0.7,
                "stream": False
            }
            
            response = requests.post(self.base_url, json=payload, headers=self.headers, timeout=30)
            print(f"DEBUG: status_code={response.status_code}, response_text={response.text}")
            response.raise_for_status()
            
            result = response.json()
            answer = result['choices'][0]['message']['content'].strip()
            # Remove duplicate user name at start if present
            if user_name and answer.lower().startswith(f"{user_name.lower()}, {user_name.lower()}"):
                answer = answer[len(user_name)+2:]
            elif user_name and answer.lower().startswith(f"{user_name.lower()},"):
                answer = answer[len(user_name)+1:].lstrip()
            elif answer.lower().startswith("user, user,"):
                answer = answer[10:].lstrip()
            elif answer.lower().startswith("user,"):
                answer = answer[5:].lstrip()
            return answer
            
        except requests.exceptions.RequestException as e:
            return f"Error connecting to Perplexity AI: {str(e)}"
        except KeyError as e:
            return f"Error parsing Perplexity AI response: {str(e)}"
        except Exception as e:
            return f"Unexpected error with Perplexity AI: {str(e)}"

    async def query_async(self, question: str, context: str = "", model: str = "sonar") -> str:
        """
        Asynchronously query Perplexity AI with a question
        
        Args:
            question: The question to ask
            context: Additional context for personalization
            model: The model to use (default: sonar)
        
        Returns:
            The AI response as a string
        """
        if not self.api_key:
            return "Perplexity API key not configured. Please set PERPLEXITY_API_KEY environment variable."
        
        try:
            # Combine context with question for personalization
            full_prompt = f"{context}\n\nQuestion: {question}" if context else question
            
            payload = {
                "model": model,
                "messages": [
                    {
                        "role": "system",
                        "content": "You are JARVIS, an intelligent AI assistant. Provide helpful, accurate, and concise responses. Use real-time information when available."
                    },
                    {
                        "role": "user",
                        "content": full_prompt
                    }
                ],
                "max_tokens": 1000,
                "temperature": 0.7,
                "stream": False
            }
            
            async with httpx.AsyncClient(timeout=30) as client:
                response = await client.post(self.base_url, json=payload, headers=self.headers)
                response.raise_for_status()
                
                result = response.json()
                return result['choices'][0]['message']['content'].strip()
                
        except httpx.RequestError as e:
            return f"Error connecting to Perplexity AI: {str(e)}"
        except KeyError as e:
            return f"Error parsing Perplexity AI response: {str(e)}"
        except Exception as e:
            return f"Unexpected error with Perplexity AI: {str(e)}"

    def search_web(self, query: str) -> str:
        """Search the web using Perplexity's online model"""
        return self.query(f"Search the web for: {query}", model="llama-3.1-sonar-large-128k-online")
    
    def answer_question(self, question: str, user_context: str = "") -> str:
        """Answer a question with user context for personalization"""
        return self.query(question, user_context)

# Test function
if __name__ == "__main__":
    # Test the Perplexity integration
    perplexity = PerplexityAI()
    test_response = perplexity.query("What's the weather like today?")
    print(f"Test response: {test_response}")
