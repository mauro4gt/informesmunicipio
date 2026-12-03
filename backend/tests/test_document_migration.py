import importlib.util
import unittest
from pathlib import Path
from tempfile import TemporaryDirectory

import sqlalchemy as sa

migration_path = Path(__file__).resolve().parents[1] / "alembic/versions/0005_documentos_por_informe.py"
spec = importlib.util.spec_from_file_location("document_migration", migration_path)
migration = importlib.util.module_from_spec(spec)
spec.loader.exec_module(migration)


class DocumentMigrationTest(unittest.TestCase):
    def test_preserves_legacy_and_skips_unattributed_files(self):
        with TemporaryDirectory() as directory, sa.create_engine("sqlite://").begin() as connection:
            root = Path(directory)
            table = sa.Table(
                "informes", sa.MetaData(),
                sa.Column("id", sa.Integer, primary_key=True),
                sa.Column("numero", sa.String),
                sa.Column("proyecto_nombre", sa.String),
                sa.Column("docx_path", sa.String),
                sa.Column("pdf_path", sa.String),
            )
            table.create(connection)
            unique = root / "PRD-PP-2026-0001_PRUEBA.docx"
            shared = root / "PRD-PP-2026-0002_PRUEBA.pdf"
            missing = root / "PRD-PP-2026-0003_PRUEBA.pdf"
            unique.write_bytes(b"original")
            shared.write_bytes(b"ambiguous")
            rows = [
                (1, "PRD-PP-2026-0001", str(unique), None),
                (2, "PRD-PP-2026-0002", None, str(shared)),
                (3, "PRD-PP-2026-0002", None, None),
                (4, "PRD-PP-2026-0003", None, str(missing)),
            ]
            connection.execute(table.insert(), [
                dict(id=identifier, numero=number, proyecto_nombre="PRUEBA", docx_path=docx, pdf_path=pdf)
                for identifier, number, docx, pdf in rows
            ])
            with self.assertLogs(migration.logger, "WARNING") as messages:
                migration.migrate_documents(connection, root)
                migration.migrate_documents(connection, root)
            self.assertTrue(any("ruta compartida" in msg for msg in messages.output))
            self.assertTrue(any("archivo histórico ausente" in msg for msg in messages.output))
            records = connection.execute(sa.select(table).order_by(table.c.id)).mappings().all()
            self.assertEqual(Path(records[0].docx_path).read_bytes(), b"original")
            self.assertEqual(unique.read_bytes(), b"original")
            self.assertEqual(records[1].pdf_path, str(shared))
            self.assertEqual(records[3].pdf_path, str(missing))
            self.assertFalse((root / "informes" / "2").exists())


if __name__ == "__main__":
    unittest.main()
