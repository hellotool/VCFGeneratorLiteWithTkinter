import re
import time
from io import StringIO

from vcf_generator_lite.core.vcf_generator import VCFGeneratorTask
from vcf_generator_lite.models.phone_detector import PhoneRule

TEST_PHONE_RULES = [
    PhoneRule(length=11, regex=re.compile(r"^1[3-9]\d{9}$")),
]

LINE_COUNT = 20000


def build_input() -> str:
    return "\n".join(f"用户{i}\t138{i:08d}" for i in range(LINE_COUNT))


class TestStopBeforeStart:
    """启动前就停止时，一条都不该写出去"""

    def test_nothing_is_written(self):
        output_io = StringIO()
        task = VCFGeneratorTask(
            input_io=build_input(),
            output_io=output_io,
            phone_rules=TEST_PHONE_RULES,
        )

        task.stop()
        task.start()
        task.join(timeout=30.0)

        assert not task.is_alive()
        assert task.result is not None
        assert task.result.exception is None
        assert task.result.completed is False
        assert task.result.saved_count == 0
        assert output_io.getvalue() == ""


class TestStopAfterFirstProgress:
    """首次进度后停止，已写出的条目要留在输出里"""

    def test_partial_output_is_kept(self):
        output_io = StringIO()
        task = VCFGeneratorTask(
            input_io=build_input(),
            output_io=output_io,
            phone_rules=TEST_PHONE_RULES,
        )

        task.start()
        deadline = time.monotonic() + 30.0
        while task.progress().processed < 1:
            assert time.monotonic() < deadline
            time.sleep(0.001)
        task.stop()
        task.join(timeout=30.0)

        assert not task.is_alive()
        assert task.result is not None
        assert task.result.exception is None
        assert task.result.completed is False
        assert 0 < task.result.saved_count < LINE_COUNT

        records = [record for record in output_io.getvalue().split("\n\n") if record.strip()]
        assert len(records) == task.result.saved_count
