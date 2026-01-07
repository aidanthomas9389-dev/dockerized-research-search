from fastapi import APIRouter

router = APIRouter()


@router.get("/papers")
def get_papers():
    return [
        {
            "id": 1,
            "title": "Example Paper",
            "authors": ["Author One"],
            "published": "2023-01-01"
        }
    ]

