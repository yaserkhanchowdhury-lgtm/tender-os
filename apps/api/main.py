from fastapi import FastAPI
from fastapi.middleware.cors import CORSMiddleware

from core.config import settings
from modules.admin.router import router as admin_router
from modules.auth.router import router as auth_router
from modules.companies.router import router as companies_router
from modules.tenders.router import router as tenders_router

app = FastAPI(
    title="TenderOS Bangladesh API",
    version="0.1.0",
    docs_url="/docs" if settings.APP_ENV != "production" else None,
)

app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"] if settings.APP_ENV == "dev" else [],
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)


@app.get("/health")
async def health():
    return {"status": "ok"}


app.include_router(auth_router, prefix=settings.API_V1_PREFIX)
app.include_router(companies_router, prefix=settings.API_V1_PREFIX)
app.include_router(tenders_router, prefix=settings.API_V1_PREFIX)
app.include_router(admin_router, prefix=settings.API_V1_PREFIX)

# Modules pending in the next pass (skeletons exist in the architecture doc,
# routers to follow): vault, ai, proposals, collaboration, notifications,
# analytics, billing.
