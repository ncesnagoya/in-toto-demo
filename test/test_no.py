"""
9.5 結合テスト
（参考: 驚異の紐づけ_結合テスト0801.xlsx/テスト表(in-toto)）
テスト表No.1,
test_create_layout01.py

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
from step_verify import ExecutingDiffCommandError


NOLMAL_END = "検証完了"  # sys.exit() return status
ERROR_SV = "SignatureVerificationError"  # return error(in)
ERROR_BH = "BadHashError"
ERROR_EDC = "ExecutingDiffCommandError"
ERROR_FNF = "FileNotFoundError"  # return print文
ERROR_RV = "RuleVerificationError"
ERROR_LE = "LayoutExpiredError"  # return error(in)
ERROR_MIS = "Layout fileと一致しない"

# test of run_demo10.py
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


# # .shファイルを
# def setup():
#     print()
#     pass

# timing: code, code_build, build_pack, packの4種どれか
@pytest.mark.parametrize(
        "layout, timing, extra_kwargs, expected",
        [
            (LAYOUT, "code", {"ch_layout": "test_create_layout01.py",
                              "ch_script": "test_no01.sh"}, NOLMAL_END),
            (LAYOUT, "code_build", {"ch_layout": "test_create_layout03.py",
                                    "ch_script": "test_no03.sh"}, NOLMAL_END),
            (LAYOUT, "code_build", {"ch_layout": "test_create_layout04.py",
                                    "ch_script": ""}, ERROR_SV),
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
        erroname = {type(e).__name__}
        # print(erroname)
        traceback.print_exc()
        assert expected in erroname

    except BadHashError as e:
        erroname = {type(e).__name__}
        # print(erroname)
        traceback.print_exc()
        assert expected in erroname

    except ExecutingDiffCommandError as e:
        erroname = {type(e).__name__}
        # print(erroname)
        traceback.print_exc()
        assert expected in erroname

    except FileNotFoundError as e:
        erroname = {type(e).__name__}
        # print(erroname)
        traceback.print_exc()
        assert expected in erroname

    except RuleVerificationError as e:
        erroname = {type(e).__name__}
        # print(erroname)
        traceback.print_exc()
        assert expected in erroname

    except LayoutExpiredError as e:
        erroname = {type(e).__name__}
        # print(erroname)
        traceback.print_exc()
        assert expected in erroname
