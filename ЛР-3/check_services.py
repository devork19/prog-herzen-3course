"""Локальная проверка взаимодействия Greeter, Recommendations и Marketplace."""
import os
import subprocess
import sys
import time
from pathlib import Path
import requests
import grpc

root = Path(__file__).resolve().parent
processes = []

def start(command, cwd):
    process = subprocess.Popen(command, cwd=cwd, stdout=subprocess.DEVNULL, stderr=subprocess.DEVNULL)
    processes.append(process)
    return process

def wait_http():
    for _ in range(50):
        try:
            return requests.get('http://127.0.0.1:8000/openapi.json', timeout=1)
        except requests.RequestException:
            time.sleep(.2)
    raise RuntimeError('Marketplace не запустился')

try:
    start([sys.executable, 'greeter_server.py'], root)
    with grpc.insecure_channel('localhost:50051') as channel:
        grpc.channel_ready_future(channel).result(timeout=10)
    subprocess.run([sys.executable, 'greeter_client.py'], cwd=root, check=True)
    processes.pop().terminate()
    # Ждём освобождения порта до запуска второго gRPC-сервиса.
    time.sleep(1)
    rec = start([sys.executable, 'recommendations.py'], root / 'microservices' / 'recommendations')
    with grpc.insecure_channel('localhost:50051') as channel:
        grpc.channel_ready_future(channel).result(timeout=10)
    start([sys.executable, '-m', 'uvicorn', 'marketplace:app', '--port', '8000'],
          root / 'microservices' / 'marketplace')
    wait_http()
    response = requests.get('http://127.0.0.1:8000/api/v1/recommendations',
                            params={'user_id': 1, 'category': 'science_fiction', 'max_results': 2}, timeout=5)
    print('Рекомендации:', response.status_code, response.json())
    assert response.status_code == 200 and len(response.json()) == 2
    invalid = requests.get('http://127.0.0.1:8000/api/v1/recommendations', params={'user_id': 1, 'max_results': 50}, timeout=5)
    print('Неверные параметры:', invalid.status_code)
    assert invalid.status_code == 422
    rec.terminate()
    rec.wait(timeout=5)
    unavailable = requests.get('http://127.0.0.1:8000/api/v1/recommendations', params={'user_id': 1}, timeout=10)
    print('Сервис рекомендаций остановлен:', unavailable.status_code)
    assert unavailable.status_code == 503
finally:
    for process in processes:
        if process.poll() is None:
            process.terminate()
        process.wait(timeout=5)
