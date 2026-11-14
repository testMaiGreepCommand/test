import sqlalchemy
from sqlalchemy import *


wall_paper_engine = create_engine(
    url=settings.DATABASE_URL,
    echo=False,
    pool_size=5,
    max_overflow=10
)
