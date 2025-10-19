"""create conversations and messages tables

Revision ID: 001
Revises:
Create Date: 2025-10-19

"""
from typing import Sequence, Union

from alembic import op
import sqlalchemy as sa
from sqlalchemy.dialects.postgresql import UUID, JSONB

# revision identifiers, used by Alembic.
revision: str = '001'
down_revision: Union[str, None] = None
branch_labels: Union[str, Sequence[str], None] = None
depends_on: Union[str, Sequence[str], None] = None


def upgrade() -> None:
    # Create conversations table
    op.create_table(
        'conversations',
        sa.Column('id', UUID(as_uuid=True), server_default=sa.text('gen_random_uuid()'), primary_key=True),
        sa.Column('user_id', UUID(as_uuid=True), nullable=True),
        sa.Column('created_at', sa.DateTime(timezone=True), server_default=sa.text('NOW()'), nullable=False),
        sa.Column('updated_at', sa.DateTime(timezone=True), server_default=sa.text('NOW()'), nullable=False)
    )

    # Create messages table
    op.create_table(
        'messages',
        sa.Column('id', UUID(as_uuid=True), server_default=sa.text('gen_random_uuid()'), primary_key=True),
        sa.Column('conversation_id', UUID(as_uuid=True), sa.ForeignKey('conversations.id', ondelete='CASCADE'), nullable=False),
        sa.Column('content', sa.Text(), nullable=False),
        sa.Column('sender', sa.String(10), nullable=False),
        sa.Column('timestamp', sa.DateTime(timezone=True), server_default=sa.text('NOW()'), nullable=False),
        sa.Column('status', sa.String(20), server_default='sent', nullable=False),
        sa.Column('metadata', JSONB(), server_default='{}', nullable=False),
        sa.CheckConstraint("char_length(content) >= 1 AND char_length(content) <= 5000", name='content_length_check'),
        sa.CheckConstraint("sender IN ('user', 'ai')", name='sender_check'),
        sa.CheckConstraint("status IN ('sending', 'sent', 'error')", name='status_check')
    )

    # Create index for message queries
    op.create_index('idx_messages_conversation', 'messages', ['conversation_id', 'timestamp'])

    # Create index for conversation queries
    op.create_index('idx_conversations_updated', 'conversations', ['updated_at'], unique=False)

    # Create trigger to update conversation.updated_at on message insert
    op.execute("""
        CREATE OR REPLACE FUNCTION update_conversation_timestamp()
        RETURNS TRIGGER AS $$
        BEGIN
            UPDATE conversations
            SET updated_at = NOW()
            WHERE id = NEW.conversation_id;
            RETURN NEW;
        END;
        $$ LANGUAGE plpgsql;
    """)

    op.execute("""
        CREATE TRIGGER trigger_update_conversation_timestamp
        AFTER INSERT ON messages
        FOR EACH ROW
        EXECUTE FUNCTION update_conversation_timestamp();
    """)


def downgrade() -> None:
    # Drop trigger and function
    op.execute("DROP TRIGGER IF EXISTS trigger_update_conversation_timestamp ON messages")
    op.execute("DROP FUNCTION IF EXISTS update_conversation_timestamp()")

    # Drop indexes
    op.drop_index('idx_conversations_updated', table_name='conversations')
    op.drop_index('idx_messages_conversation', table_name='messages')

    # Drop tables
    op.drop_table('messages')
    op.drop_table('conversations')
