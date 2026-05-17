from fastapi import APIRouter

router = APIRouter()

@router.get("/")
def get_inventory_summary():
    return {"module": "inventory", "status": "active"}
