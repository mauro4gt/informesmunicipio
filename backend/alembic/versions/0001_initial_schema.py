"""initial schema

Revision ID: 0001_initial_schema
Revises: 
Create Date: 2026-11-19 00:00:00

"""
from typing import Sequence, Union

from alembic import op
import sqlalchemy as sa

# revision identifiers, used by Alembic.
revision: str = "0001_initial_schema"
down_revision: Union[str, None] = None
branch_labels: Union[str, Sequence[str], None] = None
depends_on: Union[str, Sequence[str], None] = None


def upgrade() -> None:
    op.create_table(
        "usuarios",
        sa.Column("id", sa.Integer(), nullable=False),
        sa.Column("username", sa.String(length=100), nullable=False),
        sa.Column("nombre_completo", sa.String(length=200), nullable=False),
        sa.Column("rol", sa.String(length=20), nullable=False),
        sa.Column("password_hash", sa.String(length=255), nullable=False),
        sa.Column("activo", sa.Boolean(), nullable=False),
        sa.Column("created_at", sa.DateTime(timezone=True), server_default=sa.text("now()"), nullable=False),
        sa.Column("updated_at", sa.DateTime(timezone=True), server_default=sa.text("now()"), nullable=False),
        sa.PrimaryKeyConstraint("id"),
    )
    op.create_index(op.f("ix_usuarios_id"), "usuarios", ["id"], unique=False)
    op.create_index(op.f("ix_usuarios_username"), "usuarios", ["username"], unique=True)

    op.create_table(
        "contadores",
        sa.Column("id", sa.Integer(), nullable=False),
        sa.Column("anio", sa.Integer(), nullable=False),
        sa.Column("ultimo_numero", sa.Integer(), nullable=False),
        sa.PrimaryKeyConstraint("id"),
        sa.UniqueConstraint("anio", name="uq_contadores_anio"),
    )
    op.create_index(op.f("ix_contadores_anio"), "contadores", ["anio"], unique=False)

    op.create_table(
        "personas",
        sa.Column("id", sa.Integer(), nullable=False),
        sa.Column("nombre", sa.String(length=200), nullable=False),
        sa.Column("cargo", sa.String(length=200), nullable=True),
        sa.Column("activo", sa.Boolean(), nullable=False),
        sa.PrimaryKeyConstraint("id"),
    )

    op.create_table(
        "proyectos",
        sa.Column("id", sa.Integer(), nullable=False),
        sa.Column("nombre", sa.String(length=200), nullable=False),
        sa.Column("activo", sa.Boolean(), nullable=False),
        sa.PrimaryKeyConstraint("id"),
        sa.UniqueConstraint("nombre"),
    )

    op.create_table(
        "informes",
        sa.Column("id", sa.Integer(), nullable=False),
        sa.Column("numero", sa.String(length=30), nullable=False),
        sa.Column("anio", sa.Integer(), nullable=False),
        sa.Column("secuencial", sa.Integer(), nullable=False),
        sa.Column("tipo_intervencion", sa.String(length=20), nullable=False),
        sa.Column("fecha_informe", sa.Date(), nullable=False),
        sa.Column("numero_informe_cambios", sa.String(length=150), nullable=True),
        sa.Column("proyecto_nombre", sa.String(length=200), nullable=False),
        sa.Column("proyecto_version", sa.String(length=100), nullable=True),
        sa.Column("fecha_despliegue_app", sa.Date(), nullable=True),
        sa.Column("fecha_despliegue_bd", sa.Date(), nullable=True),
        sa.Column("tecnico_aseguramiento_calidad", sa.String(length=300), nullable=True),
        sa.Column("tecnico_ing_soluciones", sa.String(length=300), nullable=True),
        sa.Column("tecnico_infraestructura", sa.String(length=300), nullable=True),
        sa.Column("tecnico_base_datos", sa.String(length=300), nullable=True),
        sa.Column("pm_proyecto", sa.String(length=300), nullable=True),
        sa.Column("tipo_despliegue", sa.String(length=20), nullable=True),
        sa.Column("fecha_para_despliegue", sa.Date(), nullable=True),
        sa.Column("ventana_mantenimiento", sa.String(length=50), nullable=True),
        sa.Column("duracion_estimada", sa.String(length=100), nullable=True),
        sa.Column("componentes_despliegue", sa.String(length=50), nullable=True),
        sa.Column("informe_cambios_detalle", sa.String(length=200), nullable=True),
        sa.Column("path_repositorio", sa.String(length=500), nullable=True),
        sa.Column("antecedente", sa.Text(), nullable=True),
        sa.Column("incluye_aplicativo", sa.Boolean(), nullable=False),
        sa.Column("incluye_base_datos", sa.Boolean(), nullable=False),
        sa.Column("resultado_final", sa.String(length=60), nullable=False),
        sa.Column("notas_complementarias", sa.Text(), nullable=True),
        sa.Column("estado", sa.String(length=20), nullable=False),
        sa.Column("docx_path", sa.String(length=500), nullable=True),
        sa.Column("pdf_path", sa.String(length=500), nullable=True),
        sa.Column("creado_por_id", sa.Integer(), nullable=True),
        sa.Column("created_at", sa.DateTime(timezone=True), server_default=sa.text("now()"), nullable=False),
        sa.Column("updated_at", sa.DateTime(timezone=True), server_default=sa.text("now()"), nullable=False),
        sa.ForeignKeyConstraint(["creado_por_id"], ["usuarios.id"]),
        sa.PrimaryKeyConstraint("id"),
    )
    op.create_index(op.f("ix_informes_anio"), "informes", ["anio"], unique=False)
    op.create_index(op.f("ix_informes_id"), "informes", ["id"], unique=False)
    op.create_index(op.f("ix_informes_numero"), "informes", ["numero"], unique=True)

    op.create_table(
        "componentes",
        sa.Column("id", sa.Integer(), nullable=False),
        sa.Column("informe_id", sa.Integer(), nullable=False),
        sa.Column("orden", sa.Integer(), nullable=False),
        sa.Column("componente", sa.String(length=300), nullable=False),
        sa.Column("descripcion", sa.String(length=300), nullable=True),
        sa.Column("urls", sa.Text(), nullable=True),
        sa.Column("observaciones", sa.Text(), nullable=True),
        sa.ForeignKeyConstraint(["informe_id"], ["informes.id"], ondelete="CASCADE"),
        sa.PrimaryKeyConstraint("id"),
    )
    op.create_index(op.f("ix_componentes_informe_id"), "componentes", ["informe_id"], unique=False)

    op.create_table(
        "scripts_bd",
        sa.Column("id", sa.Integer(), nullable=False),
        sa.Column("informe_id", sa.Integer(), nullable=False),
        sa.Column("orden", sa.Integer(), nullable=False),
        sa.Column("motor_bd", sa.String(length=100), nullable=True),
        sa.Column("nombre_bd", sa.String(length=200), nullable=True),
        sa.Column("script_nombre", sa.String(length=300), nullable=True),
        sa.Column("ruta_script", sa.String(length=500), nullable=True),
        sa.Column("descripcion", sa.Text(), nullable=True),
        sa.Column("observaciones", sa.Text(), nullable=True),
        sa.ForeignKeyConstraint(["informe_id"], ["informes.id"], ondelete="CASCADE"),
        sa.PrimaryKeyConstraint("id"),
    )
    op.create_index(op.f("ix_scripts_bd_informe_id"), "scripts_bd", ["informe_id"], unique=False)

    op.create_table(
        "compromisos",
        sa.Column("id", sa.Integer(), nullable=False),
        sa.Column("informe_id", sa.Integer(), nullable=False),
        sa.Column("orden", sa.Integer(), nullable=False),
        sa.Column("descripcion", sa.Text(), nullable=False),
        sa.Column("responsable", sa.String(length=200), nullable=True),
        sa.Column("fecha_maxima", sa.String(length=50), nullable=True),
        sa.ForeignKeyConstraint(["informe_id"], ["informes.id"], ondelete="CASCADE"),
        sa.PrimaryKeyConstraint("id"),
    )
    op.create_index(op.f("ix_compromisos_informe_id"), "compromisos", ["informe_id"], unique=False)

    op.create_table(
        "firmantes",
        sa.Column("id", sa.Integer(), nullable=False),
        sa.Column("informe_id", sa.Integer(), nullable=False),
        sa.Column("orden", sa.Integer(), nullable=False),
        sa.Column("nombre", sa.String(length=200), nullable=False),
        sa.Column("cargo", sa.String(length=200), nullable=False),
        sa.ForeignKeyConstraint(["informe_id"], ["informes.id"], ondelete="CASCADE"),
        sa.PrimaryKeyConstraint("id"),
    )
    op.create_index(op.f("ix_firmantes_informe_id"), "firmantes", ["informe_id"], unique=False)

    op.create_table(
        "adjuntos",
        sa.Column("id", sa.Integer(), nullable=False),
        sa.Column("informe_id", sa.Integer(), nullable=False),
        sa.Column("tipo", sa.String(length=30), nullable=False),
        sa.Column("nombre_archivo", sa.String(length=255), nullable=False),
        sa.Column("ruta_archivo", sa.String(length=500), nullable=False),
        sa.Column("orden", sa.Integer(), nullable=False),
        sa.Column("descripcion", sa.String(length=300), nullable=True),
        sa.ForeignKeyConstraint(["informe_id"], ["informes.id"], ondelete="CASCADE"),
        sa.PrimaryKeyConstraint("id"),
    )
    op.create_index(op.f("ix_adjuntos_informe_id"), "adjuntos", ["informe_id"], unique=False)


def downgrade() -> None:
    op.drop_index(op.f("ix_adjuntos_informe_id"), table_name="adjuntos")
    op.drop_table("adjuntos")
    op.drop_index(op.f("ix_firmantes_informe_id"), table_name="firmantes")
    op.drop_table("firmantes")
    op.drop_index(op.f("ix_compromisos_informe_id"), table_name="compromisos")
    op.drop_table("compromisos")
    op.drop_index(op.f("ix_scripts_bd_informe_id"), table_name="scripts_bd")
    op.drop_table("scripts_bd")
    op.drop_index(op.f("ix_componentes_informe_id"), table_name="componentes")
    op.drop_table("componentes")
    op.drop_index(op.f("ix_informes_numero"), table_name="informes")
    op.drop_index(op.f("ix_informes_id"), table_name="informes")
    op.drop_index(op.f("ix_informes_anio"), table_name="informes")
    op.drop_table("informes")
    op.drop_table("proyectos")
    op.drop_table("personas")
    op.drop_index(op.f("ix_contadores_anio"), table_name="contadores")
    op.drop_table("contadores")
    op.drop_index(op.f("ix_usuarios_username"), table_name="usuarios")
    op.drop_index(op.f("ix_usuarios_id"), table_name="usuarios")
    op.drop_table("usuarios")
