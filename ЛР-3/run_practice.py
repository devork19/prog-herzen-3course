"""Запуск практических примеров из ноутбука после генерации protobuf."""
import json
import time
from pathlib import Path
import grpc

notebook = json.loads(Path('Protobuf_gRPC_практика.ipynb').read_text(encoding='utf-8'))
cells = notebook['cells']
scope = {'__name__': '__main__', 'grpc': grpc, 'time': time}
numbers = [9, 11, 13, 15, 17, 19, 21, 23, 26, 30, 32,
           60, 61, 62, 63, 64, 65, 70, 72, 74, 75, 77, 79, 81]
try:
    for number in numbers:
        source = ''.join(cells[number]['source'])
        source = '\n'.join(line for line in source.splitlines() if not line.startswith('!'))
        # В новых версиях protobuf неправильное присваивание Timestamp даёт TypeError.
        if number == 19:
            source = source.replace('except AttributeError as error:', 'except (AttributeError, TypeError) as error:')
        source = source.replace('await fetch_many([1, 2, 3, 4, 42])',
                                'asyncio.run(fetch_many([1, 2, 3, 4, 42]))')
        print(f'\n--- Ячейка {number} ---', flush=True)
        exec(compile(source, f'notebook_cell_{number}', 'exec'), scope)
finally:
    for name in ('stats_channel', 'library_channel'):
        if name in scope:
            scope[name].close()
    for name in ('stats_grpc_server', 'library_grpc_server'):
        if name in scope:
            scope[name].stop(grace=0).wait()
