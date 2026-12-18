from concurrent import futures
import os
import grpc

from src.proto import recommendation_pb2_grpc
from src.grpc_services.recommendation_servicer import RecommendationServicer

GRPC_PORT = int(os.getenv("GRPC_PORT", 50051))


def serve(port: int = GRPC_PORT):
    server = grpc.server(futures.ThreadPoolExecutor(max_workers=10))
    recommendation_pb2_grpc.add_RecommendationServiceServicer_to_server(
        RecommendationServicer(), server
    )
    server.add_insecure_port(f"[::]:{port}")
    server.start()
    print(f"[gRPC SERVER] Сервер рекомендаций запущен на порту {port}")
    print("[gRPC SERVER] Ожидание входящих запросов по HTTP/2...")
    try:
        server.wait_for_termination()
    except KeyboardInterrupt:
        print("\n[gRPC SERVER] Остановка сервера...")
        server.stop(0)


if __name__ == "__main__":
    serve()