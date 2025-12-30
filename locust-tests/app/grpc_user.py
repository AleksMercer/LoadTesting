from locust import User, task, between, events
import grpc
import time
import random

from glossary_pb2 import GetTermRequest, SearchTermsRequest
from glossary_pb2_grpc import GlossaryServiceStub
from config import GRPC_HOST, TERM_IDS

class GrpcUser(User):
    """Пользователь для нагрузочного тестирования gRPC сервиса"""
    wait_time = between(0.5, 2.0)
    
    # Статические данные для запросов
    SEARCH_QUERIES = ["a", "e", "tech", "data", "code", "api", "web", "cloud"]
    
    def __init__(self, *args, **kwargs):
        super().__init__(*args, **kwargs)
        self.channel = None
        self.stub = None

    def on_start(self):
        """Инициализация подключения при старте пользователя"""
        self.channel = grpc.insecure_channel(GRPC_HOST)
        self.stub = GlossaryServiceStub(self.channel)

    def _execute_grpc_call(self, method_name, request, timeout=10):
        """
        Универсальный метод для выполнения gRPC вызовов
        с замером времени и обработкой ошибок
        """
        start_time = time.time()
        success = False
        error_message = None
        
        try:
            # Динамический вызов метода stub
            method = getattr(self.stub, method_name)
            method(request, timeout=timeout)
            success = True
        except grpc.RpcError as e:
            error_message = f"gRPC Error: {e.code().name}"
        except Exception as e:
            error_message = f"Exception: {str(e)}"
        
        response_time = (time.time() - start_time) * 1000  # в мс
        
        # Отправка метрики в Locust
        events.request.fire(
            request_type="gRPC",
            name=f"gRPC: {method_name}",
            response_time=response_time,
            response_length=0,
            exception=None if success else error_message
        )
        
        return success

    @task(weight=6)
    def get_term_by_id(self):
        """Получение термина по идентификатору (частая операция)"""
        term_id = random.choice(TERM_IDS)
        request = GetTermRequest(id=term_id)
        self._execute_grpc_call("GetTerm", request)

    @task(weight=4)
    def search_terms(self):
        """Поиск терминов по запросу (менее частая операция)"""
        request = SearchTermsRequest(
            query=random.choice(self.SEARCH_QUERIES),
            page=random.randint(1, 5),
            page_size=random.choice([10, 20, 50])
        )
        self._execute_grpc_call("SearchTerms", request)

    def on_stop(self):
        """Очистка ресурсов при остановке пользователя"""
        if self.channel:
            self.channel.close()