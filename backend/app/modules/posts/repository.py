from sqlmodel import Session,select
from app.modules.posts.models.entity import Post


class PostRepository:
    """Data-access layer for reading and persisting Facebook posts."""

    @staticmethod
    def list_posts(db: Session, from_date=None, to_date=None):
        """Query posts with `from_date <= created_time < to_date`, newest first."""
        statement = select(Post)
        if from_date is not None:
            statement = statement.where(Post.created_time >= from_date)
        if to_date is not None:
            statement = statement.where(Post.created_time < to_date)
        return db.exec(statement.order_by(Post.created_time.desc())).all()

    @staticmethod
    def get_by_id(db: Session, post_id: str):
        """Fetch a single post by its Facebook post ID."""
        return db.get(Post, post_id)
