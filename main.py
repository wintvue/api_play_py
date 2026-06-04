from fastapi import FastAPI

app = FastAPI(title="API Play Python", description="A FastAPI project")


@app.get("/")
async def root():
    return {"message": "Hello World"}


@app.get("/health")
async def health_check():
    return {"status": "healthy"}
