from scheduler.reporter import generate_daily_report
import pytest


@pytest.mark.anyio
async def test_generate_report_path():
    path = await generate_daily_report('json')
    assert path.endswith('.json')


