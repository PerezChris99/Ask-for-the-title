"""Create the durable call, turn, red-flag, ending and SMS schema.

Revision ID: 20261228_0001
Revises:
"""
from alembic import op
import sqlalchemy as sa

revision = "20261228_0001"
down_revision = None
branch_labels = None
depends_on = None


def upgrade() -> None:
    op.create_table(
        "calls",
        sa.Column("id", sa.Integer(), primary_key=True),
        sa.Column("call_sid", sa.String(length=64), nullable=False),
        sa.Column("caller_phone", sa.String(length=32), nullable=False),
        sa.Column("turns", sa.Integer(), nullable=False),
        sa.Column("flags_caught", sa.Integer(), nullable=False),
        sa.Column("ending", sa.String(length=32), nullable=True),
        sa.Column("duration_ms", sa.Integer(), nullable=True),
        sa.Column("created_at", sa.DateTime(timezone=True), nullable=False),
    )
    op.create_index("ix_calls_call_sid", "calls", ["call_sid"], unique=True)
    op.create_index("ix_calls_ending", "calls", ["ending"], unique=False)

    op.create_table(
        "call_turns",
        sa.Column("id", sa.Integer(), primary_key=True),
        sa.Column("call_id", sa.Integer(), sa.ForeignKey("calls.id", ondelete="CASCADE"), nullable=False),
        sa.Column("turn_number", sa.Integer(), nullable=False),
        sa.Column("speaker", sa.String(length=16), nullable=False),
        sa.Column("text", sa.Text(), nullable=False),
        sa.Column("created_at", sa.DateTime(timezone=True), nullable=False),
    )
    op.create_index("ix_call_turns_call_id", "call_turns", ["call_id"], unique=False)

    op.create_table(
        "red_flags",
        sa.Column("id", sa.Integer(), primary_key=True),
        sa.Column("call_id", sa.Integer(), sa.ForeignKey("calls.id", ondelete="CASCADE"), nullable=False),
        sa.Column("code", sa.String(length=40), nullable=False),
        sa.Column("caught", sa.Boolean(), nullable=False),
        sa.Column("evidence", sa.Text(), nullable=True),
        sa.Column("broker_excuse", sa.Text(), nullable=True),
        sa.Column("created_at", sa.DateTime(timezone=True), nullable=False),
        sa.UniqueConstraint("call_id", "code", name="uq_red_flags_call_code"),
    )
    op.create_index("ix_red_flags_call_id", "red_flags", ["call_id"], unique=False)

    op.create_table(
        "endings",
        sa.Column("id", sa.Integer(), primary_key=True),
        sa.Column("call_id", sa.Integer(), sa.ForeignKey("calls.id", ondelete="CASCADE"), nullable=False),
        sa.Column("ending", sa.String(length=32), nullable=False),
        sa.Column("debrief_text", sa.Text(), nullable=False),
        sa.Column("sms_sent", sa.Boolean(), nullable=False),
        sa.Column("created_at", sa.DateTime(timezone=True), nullable=False),
        sa.UniqueConstraint("call_id", name="uq_endings_call_id"),
    )
    op.create_index("ix_endings_ending", "endings", ["ending"], unique=False)

    op.create_table(
        "sms_log",
        sa.Column("id", sa.Integer(), primary_key=True),
        sa.Column("call_sid", sa.String(length=64), nullable=False),
        sa.Column("ending", sa.String(length=32), nullable=False),
        sa.Column("to_phone", sa.String(length=32), nullable=False),
        sa.Column("body", sa.Text(), nullable=False),
        sa.Column("twilio_sid", sa.String(length=64), nullable=True),
        sa.Column("status", sa.String(length=16), nullable=False),
        sa.Column("created_at", sa.DateTime(timezone=True), nullable=False),
        sa.UniqueConstraint("call_sid", "ending", name="uq_sms_log_call_ending"),
    )
    op.create_index("ix_sms_log_call_sid", "sms_log", ["call_sid"], unique=False)
    op.create_index("ix_sms_log_to_phone", "sms_log", ["to_phone"], unique=False)
    op.create_index("ix_sms_log_twilio_sid", "sms_log", ["twilio_sid"], unique=False)


def downgrade() -> None:
    op.drop_index("ix_sms_log_twilio_sid", table_name="sms_log")
    op.drop_index("ix_sms_log_to_phone", table_name="sms_log")
    op.drop_index("ix_sms_log_call_sid", table_name="sms_log")
    op.drop_table("sms_log")
    op.drop_index("ix_endings_ending", table_name="endings")
    op.drop_table("endings")
    op.drop_index("ix_red_flags_call_id", table_name="red_flags")
    op.drop_table("red_flags")
    op.drop_index("ix_call_turns_call_id", table_name="call_turns")
    op.drop_table("call_turns")
    op.drop_index("ix_calls_ending", table_name="calls")
    op.drop_index("ix_calls_call_sid", table_name="calls")
    op.drop_table("calls")
