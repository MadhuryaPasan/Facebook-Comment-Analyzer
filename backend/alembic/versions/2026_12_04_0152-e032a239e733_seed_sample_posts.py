"""seed_sample_posts

Revision ID: e032a239e733
Revises: 09e07fe40002
Create Date: 2026-12-04 01:52:30.316739

"""
from datetime import datetime, timezone
from typing import Sequence, Union

from alembic import op
import sqlalchemy as sa


# revision identifiers, used by Alembic.
revision: str = 'e032a239e733'
down_revision: Union[str, Sequence[str], None] = '09e07fe40002'
branch_labels: Union[str, Sequence[str], None] = None
depends_on: Union[str, Sequence[str], None] = None

UTC = timezone.utc
SEEDED_AT = datetime(2026, 12, 4, 0, 0, tzinfo=UTC)

# Snapshot of the table, so this migration doesn't break if the Post model changes later
posts_table = sa.table(
    "posts",
    sa.column("post_id", sa.String),
    sa.column("message", sa.Text),
    sa.column("image_url", sa.Text),
    sa.column("created_time", sa.DateTime(timezone=True)),
    sa.column("is_hidden", sa.Boolean),
    sa.column("comment_count", sa.Integer),
    sa.column("share_count", sa.Integer),
    sa.column("reaction_like", sa.Integer),
    sa.column("reaction_love", sa.Integer),
    sa.column("reaction_care", sa.Integer),
    sa.column("reaction_haha", sa.Integer),
    sa.column("reaction_wow", sa.Integer),
    sa.column("reaction_sad", sa.Integer),
    sa.column("reaction_angry", sa.Integer),
    sa.column("last_synced_at", sa.DateTime(timezone=True)),
)


def _post(post_id, message, created_time, comments, shares, reactions, image_url=None, is_hidden=False):
    like, love, care, haha, wow, sad, angry = reactions
    return {
        "post_id": post_id,
        "message": message,
        "image_url": image_url,
        "created_time": created_time,
        "is_hidden": is_hidden,
        "comment_count": comments,
        "share_count": shares,
        "reaction_like": like,
        "reaction_love": love,
        "reaction_care": care,
        "reaction_haha": haha,
        "reaction_wow": wow,
        "reaction_sad": sad,
        "reaction_angry": angry,
        "last_synced_at": SEEDED_AT,
    }


# reactions = (like, love, care, haha, wow, sad, angry)
SAMPLE_POSTS = [
    _post("1029384756_5566778899", "Our new rice & curry menu is live! Order now.",
          datetime(2026, 11, 20, 10, 15, tzinfo=UTC), 84, 12, (120, 35, 8, 4, 6, 1, 0)),
    _post("1029384756_6677889900", "Delivery update: we now deliver until 10 pm.",
          datetime(2026, 11, 10, 9, 0, tzinfo=UTC), 30, 5, (42, 12, 3, 2, 1, 4, 3)),
    _post("1029384756_7788990011", "Weekend special: 20% off all family meals!",
          datetime(2026, 11, 28, 8, 30, tzinfo=UTC), 56, 21, (98, 40, 5, 3, 9, 0, 1),
          image_url="https://images.pexels.com/photos/34469327/pexels-photo-34469327.jpeg"),
    _post("1029384756_8899001122", "We're sorry about the delays last night. Here's what happened.",
          datetime(2026, 11, 25, 18, 45, tzinfo=UTC), 112, 8, (35, 4, 22, 1, 2, 18, 27)),
    _post("1029384756_9900112233", "Guess the secret ingredient in our new kottu 🤔",
          datetime(2026, 12, 1, 12, 0, tzinfo=UTC), 64, 3, (71, 15, 2, 19, 11, 0, 0)),
    _post("1029384756_1122334455", "Old promo post (hidden).",
          datetime(2026, 10, 5, 7, 0, tzinfo=UTC), 4, 0, (10, 1, 0, 0, 0, 0, 0), is_hidden=True),
]


def upgrade() -> None:
    """Insert sample posts."""
    op.bulk_insert(posts_table, SAMPLE_POSTS)


def downgrade() -> None:
    """Remove the sample posts."""
    op.execute(
        posts_table.delete().where(
            posts_table.c.post_id.in_([p["post_id"] for p in SAMPLE_POSTS])
        )
    )
