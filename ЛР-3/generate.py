"""Генерация Python-кода из .proto для Windows и других ОС."""
import subprocess
import sys
from pathlib import Path

root = Path(__file__).resolve().parent
files = ['library/v1/library.proto', 'library/v1/library_service.proto',
         'evolution/v1/user.proto', 'evolution/v2/user.proto',
         'encoding_demo.proto', 'helloworld.proto', 'stats.proto']
subprocess.run([sys.executable, '-m', 'grpc_tools.protoc', '-I', 'protos',
                '--python_out=.', '--pyi_out=.', '--grpc_python_out=.'] +
               ['protos/' + f for f in files], cwd=root, check=True)
for name in ('recommendations', 'marketplace'):
    subprocess.run([sys.executable, '-m', 'grpc_tools.protoc', '-I', '../protos',
                    '--python_out=.', '--pyi_out=.', '--grpc_python_out=.',
                    '../protos/recommendations.proto'],
                   cwd=root / 'microservices' / name, check=True)
print('Python-код из proto-файлов создан')
