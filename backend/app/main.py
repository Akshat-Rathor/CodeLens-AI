import traceback

from fastapi import FastAPI, HTTPException
from pydantic import BaseModel, HttpUrl

from app.pipeline import index_repository, ask_repository


app = FastAPI(
    title="CodeLens AI",
    description="Intelligent Codebase Understanding & Debugging Platform",
    version="1.0.0"
)


class RepositoryRequest(BaseModel):
    github_url: HttpUrl


class QuestionRequest(BaseModel):
    github_url: HttpUrl
    query: str


@app.get("/")
def home():
    return {"message": "CodeLens AI is running!"}


@app.post("/repository/analyze")
def analyze_repository(request: RepositoryRequest):
    try:
        return index_repository(str(request.github_url))
    except Exception as error:
        raise HTTPException(
            status_code=400,
            detail=str(error)
        )



@app.post("/repository/ask")
def ask_question(request: QuestionRequest):
    if not request.query.strip():
        raise HTTPException(
            status_code=400,
            detail="Query cannot be empty."
        )

    try:
        return ask_repository(
            str(request.github_url),
            request.query
        )

    except ValueError as error:
        raise HTTPException(
            status_code=400,
            detail=str(error)
        )

    except Exception as error:
        traceback.print_exc()
        raise HTTPException(
            status_code=500,
            detail=str(error)
        )


from fastapi.middleware.cors import CORSMiddleware

app.add_middleware(
    CORSMiddleware,
    allow_origins=["http://localhost:5173"],
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)