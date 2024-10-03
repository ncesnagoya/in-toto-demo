"""
9.5 結合テスト
（参考: 驚異の紐づけ_結合テスト0801.xlsx/テスト表(in-toto)）
テスト表No.1,
test_create_layout1.py

環境変数セット
export PYTHONPATH="/home/vagrant/demo2/run_demo10.py:$PYTHONPATH"
"""

# import os
import pytest
import traceback
import subprocess
# from in_toto import runlib
# from in_toto.models.metadata import Metadata, Envelope
# from securesystemslib import interface
# from in_toto.models.link import Link, FILENAME_FORMAT
# from securesystemslib.signer import SSlibSigner
# import step_verify
import run_demo10
from in_toto.exceptions import (
    SignatureVerificationError,
    RuleVerificationError,
    LayoutExpiredError
)
from securesystemslib.exceptions import BadHashError
from step_verify import ExecutingDiffCommandError


val1 = "Step検証完了"  # sys.exit() return status
val2 = "SignatureVerificationError"  # return error(in)
val3 = "BadHashError"
val4 = "ExecutingDiffCommandError"
val5 = "FileNotFoundError"  # return print文
val6 = "RuleVerificationError"
val7 = "LayoutExpiredError"  # return error(in)
val8 = "Layout fileと一致しない"

# test of run_demo10.py


@pytest.fixture(params=[("create_layout10.py", val1, "test_create_layout1.py", None),
                        ("test_create_layout1.py", val1, val3)])
def reset(request):
    # 前処理にif文○なら.shを書き換える関数呼ぶ、▲ならmakefileを書き換える関数呼ぶ等
    yield request.param
    print("後処理")
    # os.chdir("..")
    reset = ["python3", "run_demo10.py", "-c"]
    subprocess.run(reset, timeout=1)
    # os.chdir("test_integration")


# .shファイルを
def setup():
    print()
    pass


def test_run_demo10(reset):
    """
    test method run_demo10.py/create_layout()
    """
    # create_layout()の実行
    create_layout_path, expectval, layout, script = reset
    try:
        result = run_demo10.supply_chain(create_layout_path, layout)
        assert expectval in result

    except SignatureVerificationError as e:
        erroname = {type(e).__name__}
        # print(erroname)
        traceback.print_exc()
        assert expectval in erroname

    except BadHashError as e:
        erroname = {type(e).__name__}
        # print(erroname)
        traceback.print_exc()
        assert expectval in erroname

    except ExecutingDiffCommandError as e:
        erroname = {type(e).__name__}
        # print(erroname)
        traceback.print_exc()
        assert expectval in erroname

    except FileNotFoundError as e:
        erroname = {type(e).__name__}
        # print(erroname)
        traceback.print_exc()
        assert expectval in erroname

    except RuleVerificationError as e:
        erroname = {type(e).__name__}
        # print(erroname)
        traceback.print_exc()
        assert expectval in erroname

    except LayoutExpiredError as e:
        erroname = {type(e).__name__}
        # print(erroname)
        traceback.print_exc()
        assert expectval in erroname
