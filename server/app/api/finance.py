from fastapi import APIRouter

router = APIRouter()

@router.get("/")
def get_finance_summary():
    return {"module": "finance", "status": "active"}
