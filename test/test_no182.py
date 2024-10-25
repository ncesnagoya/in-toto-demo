"""
9.5 結合テスト
（参考: 驚異の紐づけ_結合テスト0801.xlsx/テスト表(in-toto)）
テスト表No.1,
test_create_layout182.py

環境変数セット
export PYTHONPATH="/home/vagrant/demo2/run_demo10.py:$PYTHONPATH"
"""
import os
import unittest
import traceback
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


class test_run_demo10(unittest.TestCase):
    """
    test of run_demo10.py
    """
    def test_run_demo10(self):
        """
        test method run_demo10.py/create_layout()
        """
        # 実行したいファイル名
        # .pyのあとに引数Aをもたせる？:
        # A: 入力となるLayout fileと期待する出力結果をjsonファイルにまとめたもの
        create_layout_path = "test_create_layout182.py"
        expectval = val1

        # create_layout()の実行
        try:
            result = run_demo10.supply_chain(create_layout_path)
            if expectval in result:
                print("判定OK")
            else:
                print("判定NG")
        except SignatureVerificationError as e:
            erroname = {type(e).__name__}
            # print(erroname)
            traceback.print_exc()
            if expectval in erroname:
                print("判定OK")
            else:
                print("判定NG")
        except BadHashError as e:
            erroname = {type(e).__name__}
            # print(erroname)
            traceback.print_exc()
            if expectval in erroname:
                print("判定OK")
            else:
                print("判定NG")
        except ExecutingDiffCommandError as e:
            erroname = {type(e).__name__}
            # print(erroname)
            traceback.print_exc()
            if expectval in erroname:
                print("判定OK")
            else:
                print("判定NG")
        except FileNotFoundError as e:
            erroname = {type(e).__name__}
            # print(erroname)
            traceback.print_exc()
            if expectval in erroname:
                print("判定OK")
            else:
                print("判定NG")
        except RuleVerificationError as e:
            erroname = {type(e).__name__}
            # print(erroname)
            traceback.print_exc()
            if expectval in erroname:
                print("判定OK")
            else:
                print("判定NG")
        except LayoutExpiredError as e:
            erroname = {type(e).__name__}
            # print(erroname)
            traceback.print_exc()
            if expectval in erroname:
                print("判定OK")
            else:
                print("判定NG")
        except Exception:
            traceback.print_exc()


if __name__ == "__main__":
    # currentパスの表示
    cwd = os.getcwd()
    print(cwd)
    # os.chdir("..")
    unittest.main()
