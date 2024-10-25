# """
# 9.5 結合テスト
# （参考: 驚異の紐づけ_結合テスト0801.xlsx/テスト表(in-toto)）
# テスト表No.1,
# test_create_layout182.py

# 環境変数セット
# export PYTHONPATH="/home/vagrant/demo2/run_demo10.py:$PYTHONPATH"
# """

# import os
# import pytest
# import traceback
# import subprocess
# # from in_toto import runlib
# # from in_toto.models.metadata import Metadata, Envelope
# # from securesystemslib import interface
# # from in_toto.models.link import Link, FILENAME_FORMAT
# # from securesystemslib.signer import SSlibSigner
# # import step_verify
# import run_demo10
# from in_toto.exceptions import (
#     SignatureVerificationError,
#     RuleVerificationError,
#     LayoutExpiredError
# )
# from securesystemslib.exceptions import BadHashError
# from step_verify import ExecutingDiffCommandError


# NOLMAL_END = "検証完了"  # sys.exit() return status
# ERROR_SV = "SignatureVerificationError"  # return error(in)
# ERROR_BH = "BadHashError"
# ERROR_EDC = "ExecutingDiffCommandError"
# ERROR_FNF = "FileNotFoundError"  # return print文
# ERROR_RV = "RuleVerificationError"
# ERROR_LE = "LayoutExpiredError"  # return error(in)
# # Layout file y Link metadataの不一致エラー（タイミングごとのkeywordsで）
# ERROR_MIS_CODE = "codeLink"
# ERROR_MIS_BUILD = "buildLink"
# ERROR_MIS_PACK = "packageLink"
# # test of run_demo10.py, normal Layout file
# LAYOUT = "create_layout10.py"


# @pytest.fixture
# def reset():
#     print("前処理")
#     os.chdir("/home/vagrant/demo2")
#     reset = ["python3", "run_demo10.py", "-c"]
#     subprocess.run(reset, timeout=1)
#     # os.chdir("test_integration")

#     return {
#         "ch_layout": None,
#         "ch_script": None
#     }


# # # .shファイルを
# # def setup():
# #     print()
# #     pass

# # timing: code, code_build, build_pack, packの4種どれか
# @pytest.mark.parametrize(
#     "layout, timing, extra_kwargs, expected",
#     [
#         (LAYOUT, "code", {"ch_layout": "test_create_layout01.py",
#                           "ch_script": ""}, ERROR_FNF),
#         (LAYOUT, "code_build", {"ch_layout": "test_create_layout03.py",
#                                 "ch_script": ""}, ERROR_FNF),
#         (LAYOUT, "code_build", {"ch_layout": "test_create_layout04.py",
#                                 "ch_script": ""}, ERROR_SV),
#         (LAYOUT, "build_pack", {"ch_layout": "test_create_layout05.py",
#                                 "ch_script": ""}, ERROR_FNF),

#         (LAYOUT, "code", {"ch_layout": "test_create_layout07.py",
#                           "ch_script": ""}, ERROR_MIS_CODE),
#         (LAYOUT, "code_build", {"ch_layout": "test_create_layout09.py",
#                                 "ch_script": "test_no09.sh"}, ERROR_MIS_BUILD),
#         (LAYOUT, "build_pack", {"ch_layout": "test_create_layout11.py",
#                                 "ch_script": "test_no11.sh"}, ERROR_MIS_PACK),

#         (LAYOUT, "code", {"ch_layout": "test_create_layout182.py",
#                           "ch_script": "test_no182.sh"}, NOLMAL_END),
#         (LAYOUT, "code_build", {"ch_layout": "test_create_layout183.py",
#                                 "ch_script": "test_no183.sh"}, NOLMAL_END),
#         (LAYOUT, "build_pack", {"ch_layout": "test_create_layout184.py",
#                                 "ch_script": "test_no184.sh"}, NOLMAL_END),

#     ]
# )
# def test_run_demo10(reset, layout, timing, extra_kwargs, expected):
#     """
#     test method run_demo10.py/create_layout()
#     """
#     with pytest.raises(SignatureVerificationError, match=expected):
#         kwargs = {**reset, **extra_kwargs}
#         result = run_demo10.supply_chain(layout, timing, **kwargs)
#         assert expected in result
#     with pytest.raises(BadHashError, match=expected):
    
#     with pytest.raises(ExecutingDiffCommandError, match=expected):
    
#     with pytest.raises(FileNotFoundError, match=expected):
    
#     with pytest.raises(RuleVerificationError, match=expected):
    
#     with pytest.raises(LayoutExpiredError, match=expected):
    
#     with pytest.raises(SystemExit, match=expected):

#     # except SystemExit as e:
#     #     errname = {type(e).__name__}
#     #     # print(erroname)
#     #     errmsg = traceback.print_exc()
#     #     assert expected in errmsg
    
#     # create_layout()の実行
#     kwargs = {**reset, **extra_kwargs}
#     result = run_demo10.supply_chain(layout, timing, **kwargs)
#     assert expected in result