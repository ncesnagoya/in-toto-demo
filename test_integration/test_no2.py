"""
9.5 結合テスト
（参考: 驚異の紐づけ_結合テスト0801.xlsx/テスト表(in-toto)）
No.9,10 攻撃者はリポジトリに格納されているファイルを書き換える
Layout file Step code (materials) の書き換え
"""
import os
import unittest
# from in_toto import runlib
# from in_toto.models.metadata import Metadata, Envelope
# from securesystemslib import interface
# from in_toto.models.link import Link, FILENAME_FORMAT
# from securesystemslib.signer import SSlibSigner
# import step_verify
import run_demo10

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
    def test_supply_chain(self):
        """
        test method run_demo10.py/create_layout()
        """
        # 実行したいファイル名
        # .pyのあとに引数Aをもたせる？:
        # A: 入力となるLayout fileと期待する出力結果をjsonファイルにまとめたもの
        create_layout_path = "create_layout10.py"
        # expectval = val1

        # create_layout()の実行
        run_demo10.supply_chain(create_layout_path)
        # if result in expectval:
        #     print("判定OK")
        # else:
        #     print("判定NG")


if __name__ == "__main__":
    os.chdir("..")
    unittest.main()
