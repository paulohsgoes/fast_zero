from http import HTTPStatus
from fastapi import FastAPI
from fastapi.middleware.cors import CORSMiddleware

from fast_zero.routers import auth, todo, users
from fast_zero.schemas import Message

app = FastAPI()

# Libera acesso para o frontend React (local e futura URL de produção)
app.add_middleware(
    CORSMiddleware,
    allow_origins=[
        "http://localhost:5173",
        "http://127.0.0.1:5173",
    ],
    allow_origin_regex=r'https://.*\.vercel\.app', # Libera automaticamente seu site na Vercel!
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

app.include_router(users.router)
app.include_router(auth.router)
app.include_router(todo.router)


@app.get('/', status_code=HTTPStatus.OK, response_model=Message)
def read_root():
    return {'message': 'Batatinhas fritas voadoras'}
