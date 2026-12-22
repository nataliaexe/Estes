"""Alinha o schema com os modelos atuais.

Corrige divergencias detectadas por `alembic check` em um banco criado do zero:

- casos.titulo/historia/problema/recurso_local/solucao passam a JSONB
  (os modelos guardam texto traduzivel; strings existentes viram strings JSON,
  que `app.core.i18n.traduzir` continua lendo);
- adiciona casos.passos_visuais (JSONB, lista vazia por padrao);
- contribuicoes.embedding e papers.embedding passam a VECTOR(768), a dimensao
  configurada em EMBEDDING_DIM. Vetores de 1024 dimensoes nao podem ser
  convertidos e sao descartados; eles sao recalculaveis a partir do texto.

Revision ID: align_schema_with_models
Revises: add_data_lineage
Create Date: 2026-12-22
"""
from typing import Sequence, Union

import pgvector.sqlalchemy
import sqlalchemy as sa
from alembic import op
from sqlalchemy.dialects import postgresql

revision: str = "align_schema_with_models"
down_revision: Union[str, None] = "add_data_lineage"
branch_labels: Union[str, Sequence[str], None] = None
depends_on: Union[str, Sequence[str], None] = None

_CAMPOS_TEXTO = {
    "titulo": sa.String(length=200),
    "historia": sa.Text(),
    "problema": sa.Text(),
    "recurso_local": sa.String(length=200),
    "solucao": sa.String(length=200),
}


def upgrade() -> None:
    for coluna in _CAMPOS_TEXTO:
        op.alter_column(
            "casos",
            coluna,
            type_=postgresql.JSONB(astext_type=sa.Text()),
            postgresql_using=f"to_jsonb({coluna})",
            existing_nullable=False,
        )

    op.add_column(
        "casos",
        sa.Column(
            "passos_visuais",
            postgresql.JSONB(astext_type=sa.Text()),
            nullable=False,
            server_default=sa.text("'[]'::jsonb"),
        ),
    )

    for tabela in ("contribuicoes", "papers"):
        op.alter_column(
            tabela,
            "embedding",
            type_=pgvector.sqlalchemy.vector.VECTOR(dim=768),
            postgresql_using="NULL",
            existing_nullable=True,
        )


def downgrade() -> None:
    for tabela in ("contribuicoes", "papers"):
        op.alter_column(
            tabela,
            "embedding",
            type_=pgvector.sqlalchemy.vector.VECTOR(dim=1024),
            postgresql_using="NULL",
            existing_nullable=True,
        )

    op.drop_column("casos", "passos_visuais")

    for coluna, tipo in _CAMPOS_TEXTO.items():
        op.alter_column(
            "casos",
            coluna,
            type_=tipo,
            postgresql_using=f"({coluna} #>> '{{}}')",
            existing_nullable=False,
        )
