"""Hasta ve reçete tabloları eklendi

Revision ID: 002_patient_prescription
Revises: 001_initial_schema
Create Date: 2025-12-31 00:00:00.000000

"""
from typing import Sequence, Union

from alembic import op
import sqlalchemy as sa


# Alembic tarafından kullanılan revizyon tanımlayıcıları
revision: str = '002_patient_prescription'
down_revision: Union[str, None] = '001_initial_schema'
branch_labels: Union[str, Sequence[str], None] = None
depends_on: Union[str, Sequence[str], None] = None


def upgrade() -> None:
    """Hasta ve reçete tablolarını oluştur"""
    
    # Hastalar tablosunu oluştur
    op.create_table(
        'patients',
        sa.Column('id', sa.Integer(), nullable=False),
        sa.Column('tc_no', sa.String(11), nullable=False),
        sa.Column('first_name', sa.String(100), nullable=False),
        sa.Column('last_name', sa.String(100), nullable=False),
        sa.Column('birth_date', sa.DateTime(), nullable=True),
        sa.Column('phone', sa.String(20), nullable=True),
        sa.Column('email', sa.String(255), nullable=True),
        sa.Column('address', sa.Text(), nullable=True),
        sa.Column('blood_type', sa.String(10), nullable=True),
        sa.Column('chronic_diseases', sa.Text(), nullable=True),
        sa.Column('allergies', sa.Text(), nullable=True),
        sa.Column('created_at', sa.DateTime(), nullable=True),
        sa.Column('updated_at', sa.DateTime(), nullable=True),
        sa.PrimaryKeyConstraint('id'),
        sa.UniqueConstraint('tc_no')
    )
    op.create_index('ix_patients_tc_no', 'patients', ['tc_no'])
    
    # Reçeteler tablosunu oluştur
    op.create_table(
        'prescriptions',
        sa.Column('id', sa.Integer(), nullable=False),
        sa.Column('patient_id', sa.Integer(), nullable=False),
        sa.Column('prescription_no', sa.String(50), nullable=False),
        sa.Column('doctor_name', sa.String(200), nullable=False),
        sa.Column('hospital', sa.String(200), nullable=True),
        sa.Column('diagnosis', sa.Text(), nullable=True),
        sa.Column('prescription_date', sa.DateTime(), nullable=True),
        sa.Column('is_fulfilled', sa.Boolean(), nullable=True, server_default='0'),
        sa.Column('fulfilled_at', sa.DateTime(), nullable=True),
        sa.Column('notes', sa.Text(), nullable=True),
        sa.Column('created_at', sa.DateTime(), nullable=True),
        sa.Column('updated_at', sa.DateTime(), nullable=True),
        sa.ForeignKeyConstraint(['patient_id'], ['patients.id'], ondelete='CASCADE'),
        sa.PrimaryKeyConstraint('id'),
        sa.UniqueConstraint('prescription_no')
    )
    op.create_index('ix_prescriptions_prescription_no', 'prescriptions', ['prescription_no'])
    
    # Reçete kalemleri tablosunu oluştur
    op.create_table(
        'prescription_items',
        sa.Column('id', sa.Integer(), nullable=False),
        sa.Column('prescription_id', sa.Integer(), nullable=False),
        sa.Column('product_id', sa.Integer(), nullable=False),
        sa.Column('quantity', sa.Integer(), nullable=False),
        sa.Column('dosage', sa.String(100), nullable=True),
        sa.Column('duration_days', sa.Integer(), nullable=True),
        sa.Column('usage_instructions', sa.Text(), nullable=True),
        sa.Column('created_at', sa.DateTime(), nullable=True),
        sa.ForeignKeyConstraint(['prescription_id'], ['prescriptions.id'], ondelete='CASCADE'),
        sa.ForeignKeyConstraint(['product_id'], ['products.id'], ondelete='CASCADE'),
        sa.PrimaryKeyConstraint('id')
    )


def downgrade() -> None:
    """Hasta ve reçete tablolarını kaldır"""
    op.drop_table('prescription_items')
    op.drop_table('prescriptions')
    op.drop_table('patients')
