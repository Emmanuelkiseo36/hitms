from django.conf import settings
from django.http import FileResponse, Http404, HttpResponse


def _spa_index_path():
    path = getattr(settings, 'SPA_ROOT', None)
    if not path:
        raise Http404
    index = path / 'index.html'
    if not index.exists():
        raise Http404
    return index


def serve_spa_asset(request, path: str):
    spa_root = getattr(settings, 'SPA_ROOT', None)
    if not spa_root:
        raise Http404
    file_path = (spa_root / path).resolve()
    if not str(file_path).startswith(str(spa_root.resolve())):
        raise Http404
    if not file_path.is_file():
        raise Http404
    return FileResponse(open(file_path, 'rb'))


def serve_spa_index(request):
    index = _spa_index_path()
    return HttpResponse(index.read_text(encoding='utf-8'), content_type='text/html')
