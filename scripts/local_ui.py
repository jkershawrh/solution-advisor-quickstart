"""Loopback-only development UI and fixed-route proxy; no model key in browser."""
import os
from pathlib import Path
import httpx
from fastapi import FastAPI, Request
from fastapi.responses import FileResponse, Response, JSONResponse

app = FastAPI(docs_url=None, redoc_url=None)
AGENT = os.environ.get('LOCAL_AGENT_URL', 'http://127.0.0.1:8082')
INDEX = Path(__file__).resolve().parents[1] / 'services/solution-ui/index.html'

@app.get('/')
async def index():
    return FileResponse(INDEX)

@app.api_route('/api/v1/{operation}', methods=['GET', 'POST'])
async def proxy(operation: str, request: Request):
    if (request.method, operation) not in {('GET','tools'), ('POST','advise')}:
        return JSONResponse({'detail':'Not found'},status_code=404)
    # Same-origin browser requests only; no permissive CORS or arbitrary proxy URLs.
    origin = request.headers.get('origin')
    if origin and origin != str(request.base_url).rstrip('/'):
        return JSONResponse({'detail':'Cross-origin request rejected'},status_code=403)
    body = await request.body()
    if len(body) > 262144:
        return JSONResponse({'detail':'Request too large'},status_code=413)
    try:
        async with httpx.AsyncClient(timeout=610, trust_env=False) as client:
            result = await client.request(request.method, f'{AGENT}/api/v1/{operation}',
                                          content=body, headers={'Content-Type':'application/json'})
        return Response(result.content,status_code=result.status_code,media_type='application/json')
    except httpx.HTTPError:
        return JSONResponse({'detail':'Local agent unavailable'},status_code=502)
