from sqlalchemy.orm import Session

from app.db.base import Base
from app.db.seed import seed_demo_data
from app.db.session import engine


def bootstrap_database(db: Session) -> None:
    Base.metadata.create_all(bind=engine)
    seed_demo_data(db)
