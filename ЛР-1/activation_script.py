"""Импорт модулей и пакетов из HTTP-каталога."""
import importlib.abc
import importlib.util
import sys
from urllib.parse import urlparse
import requests

class URLLoader(importlib.abc.Loader):
    def __init__(self, url, source):
        self.url = url
        self.source = source

    def create_module(self, spec):
        return None

    def exec_module(self, module):
        module.__file__ = self.url
        exec(compile(self.source, self.url, 'exec'), module.__dict__)

class URLFinder(importlib.abc.PathEntryFinder):
    def __init__(self, base_url):
        self.base_url = base_url.rstrip('/')

    def find_spec(self, fullname, target=None):
        name = fullname.rsplit('.', 1)[-1]
        for is_package, path in ((True, f'{name}/__init__.py'), (False, f'{name}.py')):
            url = f'{self.base_url}/{path}'
            try:
                response = requests.get(url, timeout=5)
                if response.status_code == 404:
                    continue
                response.raise_for_status()
            except requests.RequestException as error:
                raise ImportError(f'Не удалось получить {url}: {error}') from error
            loader = URLLoader(url, response.content)
            spec = importlib.util.spec_from_loader(fullname, loader, origin=url, is_package=is_package)
            if is_package:
                spec.submodule_search_locations = [f'{self.base_url}/{name}']
            return spec
        return None

def url_hook(path):
    parsed = urlparse(path)
    if parsed.scheme not in ('http', 'https') or not parsed.netloc:
        raise ImportError
    return URLFinder(path)

sys.path_hooks.insert(0, url_hook)
sys.path_importer_cache.clear()

if __name__ == '__main__':
    print('Удалённый импорт подключён. Добавьте URL сервера в sys.path.')
