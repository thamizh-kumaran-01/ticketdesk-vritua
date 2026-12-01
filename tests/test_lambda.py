import importlib.util
import pathlib

LAMBDA_FILE = pathlib.Path(__file__).resolve().parent.parent / "lambda" / "file_processor.py"


def load_module():
    spec = importlib.util.spec_from_file_location("file_processor", LAMBDA_FILE)
    module = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(module)
    return module


class FakeS3:
    def __init__(self, size):
        self.size = size

    def head_object(self, Bucket, Key):
        return {"ContentLength": self.size}


def event_for(key):
    return {"Records": [{"s3": {"bucket": {"name": "demo-bucket"}, "object": {"key": key}}}]}


def test_valid_file_is_ok():
    module = load_module()
    module.s3 = FakeS3(1000)
    result = module.lambda_handler(event_for("attachments/1-ab12-report.pdf"), None)
    assert result["processed"][0]["status"] == "OK"


def test_large_file_flagged():
    module = load_module()
    module.s3 = FakeS3(10 * 1024 * 1024)
    result = module.lambda_handler(event_for("attachments/1-ab12-big.pdf"), None)
    assert result["processed"][0]["status"] == "TOO_LARGE"


def test_bad_extension_flagged():
    module = load_module()
    module.s3 = FakeS3(1000)
    result = module.lambda_handler(event_for("attachments/1-ab12-run.exe"), None)
    assert result["processed"][0]["status"] == "BAD_TYPE"
