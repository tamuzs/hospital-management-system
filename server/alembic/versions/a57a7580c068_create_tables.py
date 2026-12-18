"""create tables

Revision ID: a57a7580c068
Revises: 
Create Date: 2026-12-18 13:54:31.630920

"""
from typing import Sequence, Union

from alembic import op
import sqlalchemy as sa


revision: str = 'a57a7580c068'
down_revision: Union[str, Sequence[str], None] = None
branch_labels: Union[str, Sequence[str], None] = None
depends_on: Union[str, Sequence[str], None] = None


def upgrade() -> None:
    op.create_table('patients',
    sa.Column('id', sa.Integer(), nullable=False),
    sa.Column('national_id', sa.String(length=9), nullable=False),
    sa.Column('first_name', sa.String(), nullable=False),
    sa.Column('last_name', sa.String(), nullable=False),
    sa.Column('sex', sa.Enum('MALE', 'FEMALE', name='sex'), nullable=False),
    sa.Column('birth_date', sa.Date(), nullable=False),
    sa.Column('health_plan', sa.Enum('CLALIT', 'MACCABI', 'MEUHEDET', 'LEUMIT', name='healthplan'), nullable=False),
    sa.Column('ward', sa.Enum('ER', 'INTERNAL_A', 'INTERNAL_B', 'ICU', 'SURGERY', 'PEDIATRICS', name='ward'), nullable=False),
    sa.Column('diagnosis', sa.String(), nullable=False),
    sa.PrimaryKeyConstraint('id'),
    sa.UniqueConstraint('national_id')
    )
    op.create_table('staff',
    sa.Column('id', sa.Integer(), nullable=False),
    sa.Column('username', sa.String(), nullable=False),
    sa.Column('role', sa.Enum('DOCTOR', 'NURSE', 'SECRETARY', name='role'), nullable=False),
    sa.PrimaryKeyConstraint('id'),
    sa.UniqueConstraint('username')
    )
    op.create_table('medications',
    sa.Column('id', sa.Integer(), nullable=False),
    sa.Column('patient_id', sa.Integer(), nullable=False),
    sa.Column('name', sa.String(), nullable=False),
    sa.Column('last_given_at', sa.DateTime(timezone=True), nullable=True),
    sa.ForeignKeyConstraint(['patient_id'], ['patients.id'], ondelete='CASCADE'),
    sa.PrimaryKeyConstraint('id')
    )
    op.create_table('timeline_events',
    sa.Column('id', sa.Integer(), nullable=False),
    sa.Column('patient_id', sa.Integer(), nullable=False),
    sa.Column('type', sa.Enum('VISIT', 'MED_PRESCRIBED', 'MED_GIVEN', 'VITALS', 'DIAGNOSIS_CHANGED', name='timelineeventtype'), nullable=False),
    sa.Column('description', sa.String(), nullable=False),
    sa.Column('staff_id', sa.Integer(), nullable=False),
    sa.Column('created_at', sa.DateTime(timezone=True), server_default=sa.text('now()'), nullable=False),
    sa.ForeignKeyConstraint(['patient_id'], ['patients.id'], ondelete='CASCADE'),
    sa.ForeignKeyConstraint(['staff_id'], ['staff.id'], ),
    sa.PrimaryKeyConstraint('id')
    )
    op.create_table('vitals',
    sa.Column('id', sa.Integer(), nullable=False),
    sa.Column('patient_id', sa.Integer(), nullable=False),
    sa.Column('heart_rate', sa.Integer(), nullable=False),
    sa.Column('bp_systolic', sa.Integer(), nullable=False),
    sa.Column('bp_diastolic', sa.Integer(), nullable=False),
    sa.Column('temperature', sa.Float(), nullable=False),
    sa.Column('recorded_at', sa.DateTime(timezone=True), server_default=sa.text('now()'), nullable=False),
    sa.ForeignKeyConstraint(['patient_id'], ['patients.id'], ondelete='CASCADE'),
    sa.PrimaryKeyConstraint('id')
    )


def downgrade() -> None:
    op.drop_table('vitals')
    op.drop_table('timeline_events')
    op.drop_table('medications')
    op.drop_table('staff')
    op.drop_table('patients')
    for enum_type in ('sex', 'healthplan', 'ward', 'role', 'timelineeventtype'):
        op.execute(f'DROP TYPE {enum_type}')
