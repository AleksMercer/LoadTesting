from locust import HttpUser, task, between
import random

from config import  TERM_IDS

class RestUser(HttpUser):
    """Пользователь для нагрузочного тестирования REST API"""
    wait_time = between(0.5, 2.0)
    
    SEARCH_QUERIES = ["a", "e", "data", "tech", "code", "api", "web", "cloud"]
    PAGE_SIZES = [10, 20, 50]

    @task(weight=6)
    def retrieve_term(self):
        """Получение термина по ID (основная операция чтения)"""
        term_id = random.choice(TERM_IDS)
        with self.client.get(f"/terms/{term_id}", 
                           name="REST: GetTerm",
                           catch_response=True) as response:
            self._validate_response(response)

    @task(weight=4)
    def browse_terms(self):
        """Поиск и пагинация терминов (расширенная операция)"""
        params = {
            "query": random.choice(self.SEARCH_QUERIES),
            "page": random.randint(1, 5),
            "page_size": random.choice(self.PAGE_SIZES)
        }
        
        with self.client.get("/terms",
                           params=params,
                           name="REST: SearchTerms",
                           catch_response=True) as response:
            self._validate_response(response)

    def _validate_response(self, response):
        """Валидация ответа сервера"""
        if response.status_code == 200:
            response.success()
        elif 400 <= response.status_code < 500:
            response.failure(f"Client error: {response.status_code}")
        elif response.status_code >= 500:
            response.failure(f"Server error: {response.status_code}")
        elif response.elapsed.total_seconds() > 1.0:
            response.failure("Request timeout")