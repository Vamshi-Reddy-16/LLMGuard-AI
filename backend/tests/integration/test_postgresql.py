from __future__ import annotations

import os

import pytest

from llmguard.database import health, make_engine


pytestmark = pytest.mark.skipif(not os.getenv("DATABASE_URL"), reason="DATABASE_URL is not configured")


def test_postgresql_connection_and_transaction_rollback() -> None:
    url = os.environ["DATABASE_URL"]
    status = health(url)
    assert status.available is True
    assert status.engine.startswith("postgresql") or status.engine == "postgres"
    engine = make_engine(url)
    with engine.begin() as connection:
        connection.exec_driver_sql("CREATE TABLE IF NOT EXISTS phase17_tenant_fixture (id text primary key, organization_id text not null, project_id text not null, value text not null)")
        connection.exec_driver_sql("DELETE FROM phase17_tenant_fixture")
        connection.exec_driver_sql("INSERT INTO phase17_tenant_fixture VALUES ('a', 'org-a', 'project-a', 'safe')")
    with engine.connect() as connection:
        assert connection.exec_driver_sql("SELECT organization_id FROM phase17_tenant_fixture WHERE project_id=%s", ("project-a",)).scalar_one() == "org-a"
    with pytest.raises(RuntimeError):
        with engine.begin() as connection:
            connection.exec_driver_sql("INSERT INTO phase17_tenant_fixture VALUES ('b', 'org-a', 'project-a', 'rolled-back')")
            raise RuntimeError("fixture rollback")
    with engine.connect() as connection:
        assert connection.exec_driver_sql("SELECT COUNT(*) FROM phase17_tenant_fixture").scalar_one() == 1
    with engine.begin() as connection:
        connection.exec_driver_sql("DROP TABLE phase17_tenant_fixture")
    engine.dispose()
