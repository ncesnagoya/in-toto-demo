"""
9.5 結合テスト
（参考: 驚異の紐づけ_結合テスト0801.xlsx/テスト表(in-toto)）
テスト表No.1,
test_create_layout182.py

環境変数セット
export PYTHONPATH="/home/vagrant/demo2/run_demo10.py:$PYTHONPATH"
"""

import os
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
from step_verify import ExecutingDiffCommandError, FileMismathError


NOLMAL_END = "検証完了"  # sys.exit() return status
ERROR_SV = "SignatureVerificationError"  # return error(in)
ERROR_BH = "BadHashError"
ERROR_EDC = "ExecutingDiffCommandError"
ERROR_FNF = "FileNotFoundError"  # return print文
ERROR_RV = "RuleVerificationError"
ERROR_LE = "LayoutExpiredError"  # return error(in)
ERROR_MIS = "FileMismathError"
# test of run_demo10.py, normal Layout file
LAYOUT = "create_layout10.py"


@pytest.fixture
def reset():
    print("前処理")
    os.chdir("/home/vagrant/demo2")
    reset = ["python3", "run_demo10.py", "-c"]
    subprocess.run(reset, timeout=1)
    # os.chdir("test_integration")

    return {
        "ch_layout": None,
        "ch_script": None
    }


# timing: code, code_build, build_pack, packの4種どれか
@pytest.mark.parametrize(
    "layout, timing, extra_kwargs, expected",
    [   # 入力パラメータはtest_no_param.txt参照

        # (LAYOUT, "code", {"ch_script": "test_no31.sh"}, ERROR_BH),
        # (LAYOUT, "code_build", {"ch_script": "test_no35.sh"}, ERROR_BH),
        (LAYOUT, "code_build", {"ch_script": "test_no36.sh"}, ERROR_SV),
        # (LAYOUT, "build_pack", {"ch_script": "test_no71.sh"}, ERROR_BH),

    ]
)
def test_run_demo10(reset, layout, timing, extra_kwargs, expected):
    """
    test method run_demo10.py/create_layout()
    """
    # create_layout()の実行
    kwargs = {**reset, **extra_kwargs}
    try:
        result = run_demo10.supply_chain(layout, timing, **kwargs)
        assert expected in result

    except SignatureVerificationError as e:
        errname = {type(e).__name__}
        # print(erroname)
        traceback.print_exc()
        assert expected in errname

    except BadHashError as e:
        errname = {type(e).__name__}
        # print(erroname)
        traceback.print_exc()
        assert expected in errname

    except ExecutingDiffCommandError as e:
        errname = {type(e).__name__}
        # print(erroname)
        traceback.print_exc()
        assert expected in errname

    except FileNotFoundError as e:
        errname = {type(e).__name__}
        # print(erroname)
        traceback.print_exc()
        assert expected in errname

    except RuleVerificationError as e:
        errname = {type(e).__name__}
        # print(erroname)
        traceback.print_exc()
        assert expected in errname

    except LayoutExpiredError as e:
        errname = {type(e).__name__}
        # print(erroname)
        traceback.print_exc()
        assert expected in errname

    except FileMismathError as e:
        errname = {type(e).__name__}
        # print(erroname)
        traceback.print_exc()
        assert expected in errname
