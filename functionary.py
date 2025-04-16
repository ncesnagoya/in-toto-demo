"""
functionary.py
2024.06.24 nosho

Stepを実行するためのクラス
（実行時のカレントディレクトリ: demo2/）
<class>
    Functionary
    Client(未：必要であれば作成)
"""
from in_toto.models.metadata import Metadata, Envelope, Metablock
# 2024.11.06 in-totov3.0.0に合わせて変更
# from securesystemslib import interface
from in_toto.models._signer import (
    load_public_key_from_file,
    load_crypto_signer_from_pkcs8_file
    )
from in_toto import verifylib  # , runlib
from in_toto.runlib import (
    # in_toto_run,
    _check_signer,
    record_artifacts_as_dict,
    execute_link,
)
import step_verify
import os
import sys
import argparse
# import shlex
# import subprocess
# from shutil import copyfile
# from collections import defaultdict
from getpass import getpass
from in_toto.models.link import FILENAME_FORMAT
import in_toto.settings
from securesystemslib._gpg import functions as gpg_interface
# import in_toto_run_step
from in_toto.exceptions import (
    BadReturnValueError,
    RuleVerificationError,
    SignatureVerificationError,
    LayoutExpiredError,
)
from securesystemslib.exceptions import FormatError
# from in_toto.resolver import Resolver
from in_toto.formats import _check_hex, _check_str, _check_str_list
from in_toto.models._signer import GPGSigner
# from in_toto.common_args import parse_password_and_prompt_args
# from in_toto.resolver import Resolver
import param_msg
# import traceback

from in_toto.common_args import (
    BASE_PATH_ARGS,
    BASE_PATH_KWARGS,
    DSSE_ARGS,
    DSSE_KWARGS,
    EXCLUDE_ARGS,
    EXCLUDE_KWARGS,
    GPG_ARGS,
    GPG_HOME_ARGS,
    GPG_HOME_KWARGS,
    GPG_KWARGS,
    KEY_PASSWORD_ARGS,
    KEY_PASSWORD_KWARGS,
    LSTRIP_PATHS_ARGS,
    LSTRIP_PATHS_KWARGS,
    METADATA_DIRECTORY_ARGS,
    METADATA_DIRECTORY_KWARGS,
    # OPTS_TITLE,
    # QUIET_ARGS,
    # QUIET_KWARGS,
    RUN_TIMEOUT_ARGS,
    RUN_TIMEOUT_KWARGS,
    SIGNING_KEY_ARGS,
    SIGNING_KEY_KWARGS,
    # VERBOSE_ARGS,
    # VERBOSE_KWARGS,
    parse_password_and_prompt_args,
    sort_action_groups,
    title_case_action_groups,
)


# class Functionary():
#     """
#     StepでFunctionaryが実行する処理

#     <Arguments>
#     step_name: 実行するStep名
#     layout_path: Layout fileのパス
#     link_dir_path: link metadataのファイルパス
#     signing_key: Link metadataに署名するためのFunctionaryの鍵のファイルパス
#     pro_pubkey_path: Project ownerの署名検証鍵のファイルパス

#     <Return>

#     <Exception>


#     """
#     # 6.26 nosho クラス変数定義 基本的には# demo2/develop_repositoryからのpath
#     step_name = ""  # demo2からのpath
#     layout_path = "../owner_ecu01/root.layout"
#     link_dir_path = "."
#     signing_key = None
#     verification_keys = None
#     # 10.04 nosho inspect検証でも使えるように追記
#     inspect = False

#     layout_gpg_keyid = None
#     layout_gpg_use_default = False
#     owner_gpg_home = None
#     link_gpg_keyid = None
#     link_gpg_use_default = False
#     link_gpg_home = None
#     base_path = None
#     compact_json = False
#     record_environment = False
#     use_dsse = True
#     timeout = in_toto.settings.LINK_CMD_EXEC_TIMEOUT

#     # 10.04 nohso inspect追記
#     def __init__(self, name, priv_key_path, inspect=False):
#         self.step_name = name
#         self.signing_key = priv_key_path
#         self.inspect = inspect

#     # 10.04 nohso inspect追記
#     def set_step(self, name, priv_key_path, inspect=False):
#         self.step_name = name
#         self.signing_key = priv_key_path
#         self.inspect = inspect

#     def set_layout(self, layout_path, pro_pubkey_path):
#         self.layout_path = layout_path
#         self.verification_keys = pro_pubkey_path

#     def set_linkdir(self, link_dir_path):
#         self.link_dir_path = link_dir_path

#     def set_owner_key(self, layout_gpg_keyid,
#                       layout_gpg_use_default, owner_gpg_home):
#         self.layout_gpg_keyid = layout_gpg_keyid
#         self.layout_gpg_use_default = layout_gpg_use_default
#         self.owner_gpg_home = owner_gpg_home

#     def set_func_key(self, link_gpg_keyid,
#                      link_gpg_use_default, link_gpg_home):
#         self.link_gpg_keyid = link_gpg_keyid
#         self.link_gpg_use_default = link_gpg_use_default
#         self.link_gpg_home = link_gpg_home

#     def set_option(self, base_path, compact_json,
#                    record_environment, use_dsse, timeout):
#         self.base_path = base_path
#         self.compact_json = compact_json
#         self.record_environment = record_environment
#         self.use_dsse = use_dsse
#         self.timeout = timeout

#     def execute_step(self):
#         # 2024.10.4 nosho ディレクトリ移動は最上位の関数へ移動
#         # Stepを実行するディレクトリへ移動（demo2/develop_repository/)
#         # os.chdir("develop_repository")

#         # Layout fileを取得(シーケンス図2.1)
#         # 2024.10.10 nosho 検証メッセージ追加
#         print("Layout fileを取得")
#         metadata = Metadata.load(self.layout_path)

#         # Layout fileの検証(シーケンス図2.2)
#         # Layout fileの署名検証に必要な公開鍵を取得
#         # 6.21 nosho Layout file検証の関数を使わないように変更
#         # 2024.11.06 in-totov3.0.0に合わせて変更
#         layout_key_dict = {}
#         # layout_key_dict.update(
#         signer = load_public_key_from_file(
#             # [self.verification_keys]   # 鍵のfile pathはlist型 →str型
#             self.verification_keys
#           )
#         # )
#         layout_key_dict[signer["keyid"]] = signer

#         # Layout fileの検証(署名, 有効期限)
#         # 2024.10.10 nosho 検証メッセージ追加
#         print("Layout fileの署名検証中")
#         verifylib.verify_metadata_signatures(metadata, layout_key_dict)
#         # 2024.10.10 nosho 検証メッセージ追加
#         print("Layout fileの署名検証OK")
#         print("Layout fileの有効期限検証中")
#         layout = metadata.get_payload()
#         verifylib.verify_layout_expiration(layout)
#         # 2024.10.10 nosho 検証メッセージ追加
#         print("Layout fileの有効期限検証OK")

#         # 7.4 nosho　Stepの取得(シーケンス図2.3)
#         # 10.4 nosho Inspectも取得できるように分岐を追記
#         if not self.inspect:
#             # 2024.10.10 nosho 検証メッセージ追加
#             msg = self.step_name + " Step"
#             print(msg, "情報を取得")
#             name_list = list(step.name for step in layout.steps)
#             index = name_list.index(self.step_name)
#             step_data = layout.steps[index]
#         else:
#             # 2024.10.10 nosho 検証メッセージ追加
#             msg = self.step_name + " Inspection"
#             print(msg, "情報を取得")
#             name_list = list(inspec.name for inspec in layout.inspect)
#             index = name_list.index(self.step_name)
#             step_data = layout.inspect[index]

#         # Stepの処理(シーケンス図2.4)
#         # 7.4 nosho 追記 仮のLink metadataを取得するためにitem_listを取得
#         # 2024.10.10 nosho 検証メッセージ追加
#         print(msg, "のmaterials情報を取得")
#         materials_rlist = step_verify.get_rule_list(step_data, "materials")
#         materials_item_list = step_verify.get_item_list(materials_rule_list)

#         # 7.30　Link metadata作成前に処理する
#         # materials_list = step_verify.get_item_list(materials_rule_list)

#         """
#         7.26 仮Link metadataは作成しない
#         # stepの仮Link metadata作成
#         key = interface.import_privatekey_from_file(self.signing_key)
#         runlib.in_toto_record_start(
#           step_name=self.step_name,
#           material_list=item_list,
#           signing_key=key,
#           use_dsse=True,
#         )

#         # 7.4 nosho 追記 作成した仮Link metadataを取得
#         keyid = str(step_data.pubkeys[0])
#         unfinished_fn = UNFINISHED_FILENAME_FORMAT.format(
#             step_name=step_data.name, keyid=keyid
#         )
#         un_dir_path: str = "./"
#         unfinished_path = os.path.join(un_dir_path, unfinished_fn)
#         try:
#             unfinished_link = Metadata.load(unfinished_path)
#         except IOError:
#             # 6.12 nosho exit()追記、return文削除
#             exit("仮のLink metadataが見つかりません")
#         """
#         # materials検証
#         # 6.24 nosho
#         # materials情報がない場合はmaterials検証を行わないようにする処理はverify_step_materials内に記載
#         # 7.4 nosho 変更 追記した仮link metadataとrule_listを引数に持たせる
#         # 7.11 nosho MATCHルールのStep名に紐づくLink metadataのデータを取得
#         # データ取得とともにLink metadataの検証も行う
#         # 2024.10.10 nosho 検証メッセージ追加
#         print(msg, "のmaterials検証中")
#         chain_link_dict = step_verify.verify_step_materials(
#             # step_data,
#             materials_rule_list,
#             materials_item_list,
#             # unfinished_link,
#             layout,
#             self.link_dir_path
#         )
#         # 2024.10.10 nosho 検証メッセージ追加
#         print(msg, "のmaterials検証OK")

#         # stepのrun command実行
#         # 6.27 nosho 関数処理の変更に伴う追記
#         # 7.2 nosho 不要
#         # command_list = step_verify.get_step_data(
#         #     self.step_name,
#         #     layout,
#         #     "command"
#         # )
#         # print("run commands", step_data.expected_command)
#         # 7.2 nosho in-totoライブラリの関数を利用するよう変更
#         # step_verify.run_command(command_list)
#         # record_streams =False
#         """
#         7.30 in_toto_runでコマンド実行するため不要
#         runlib.execute_link(
#             step_data.expected_command,
#             record_streams=False,
#             timeout=3,
#             )
#         """

#         # stepのLink metadata生成＋署名
#         # 6.27 nosho 関数処理の変更に伴う追記
#         # 7.2 nosho 処理変更に伴う追記
#         # products_list = step_verify.get_step_data(step_data, "products")
#         # 7.9 nosho 追記 Link metadataを作成するためにitem_listを取得
#         # 7.30 nosho in_toto_runの引数を準備
#         # 2024.10.4 nosho 条件追記 inspect検証の場合にLinkは作成しないため
#         if not self.inspect:
#             products_rule_list = step_verify.get_rule_list(
#                 step_data, "products")
#         products_item_list = step_verify.get_item_list(products_rule_list)

#             # 2024.11.06 in-totov3.0.0に合わせて変更
#             password = None
#             # signer = interface.import_privatekey_from_file(
#             signer = load_crypto_signer_from_pkcs8_file(
#                 self.signing_key, password)

#             # 2024.10.10 nosho 検証メッセージ追加
#             print(msg, "のコマンド実行とLink metadataを生成中")
#             in_toto_run(
#                 name=self.step_name,
#                 material_list=materials_item_list,
#                 product_list=products_item_list,
#                 link_cmd_args=step_data.expected_command,
#                 signer=signer,
#                 use_dsse=True,  # 9/30追記
#                 metadata_directory=self.link_dir_path
#             )
#             # 2024.10.10 nosho 検証メッセージ追加
#             print(msg, "のコマンド実行とLink metadataの生成OK")

#             """7.26 in-toto-recordからin-toto-runへ
#             runlib.in_toto_record_stop(
#             step_name=self.step_name,
#             product_list=products_item_list,
#             signing_key=key,
#             metadata_directory=self.link_dir_path,
#             command=step_data.expected_command,
#             )
#             """

#             # 7.9 nosho 作成したLink metadataを検証のためにロード
#             keyid = str(step_data.pubkeys[0])
#             filename = FILENAME_FORMAT.format(
#                 step_name=step_data.name, keyid=keyid
#             )
#             # print("filename", filename)
#             finished_path = os.path.join(self.link_dir_path, filename)

#             try:
#                 finished_link = Metadata.load(finished_path)
#             except IOError as e:
#                 exit("指定したLink metadataが存在しません", e)

#             # 7.30 nosho finised_linkをchain_link_dictに追加
#             link = finished_link.get_payload()
#             chain_link_dict[step_data.name] = link
#             # print("chain_link_dict", chain_link_dict)

#             # productsの検証
#             # 7.11 nosho MATCHルールのStep名に紐づくLink metadataのデータを取得
#             # データ取得とともにLink metadataの検証も行う
#             # 7.30 アーティファクトルール検証を最後に実施
#             # 2024.10.10 nosho 検証メッセージ追加
#             print(msg, "のproducts検証中")

#             verifylib.verify_item_rules(
#                 step_data.name,
#                 "materials",
#                 step_data.expected_materials,
#                 chain_link_dict
#             )

#             verifylib.verify_item_rules(
#                 step_data.name,
#                 "products",
#                 step_data.expected_products,
#                 chain_link_dict
#             )
#             # 2024.10.10 nosho 検証メッセージ追加
#             print(msg, "のproducts検証OK")
#             print(msg, "Step 完了")

#         else:
#             print("Inspection 完了")
#         """
#         step_verify.verify_step_products(
#             step_data,
#             rule_list,
#             finished_link,
#             layout,
#             self.link_dir_path
#         )
#         """
#         # 2024.10.4 nosho ディレクトリ移動は最上位の関数へ移動
#         # os.chdir("..")  # 最後にdemo2ディレクトリへ戻る

# 6.27 nosho classにする必要がなかったため、layout fileの作成関数はrun_demoXX.pyへ記述
# class ProjectOwner():
#     """
#     layout fileを作成するためのクラス

#     <Arguments>
#     py_cmd: pythonの実行コマンド
#     layout_cmd: layout fileが作成できるコマンド
#     create_layout_cmd: layout fileの作成を実行するコマンド

#     """
#     py_cmd = "python3"
#     # layout_cmd = ""
#     create_layout_cmd = ""

#     def __init__(self, layout_cmd):
#         # self.layout_cmd = layout_cmd
#         self.create_layout_cmd = " ".join([self.py_cmd, layout_cmd])

#     def create_layout(self):
#         print("Define supply chain layout (Project owner)")
#         # self.prompt_key("Define supply chain layout (Project owner)")
#         # pronpt_key()を使う必要がないか？
#         os.chdir("owner_ecu01")
#         # create_layout_cmd = "python3 create_layout9.py"
#         print(self.create_layout_cmd)
#         subprocess.call(shlex.split(self.create_layout_cmd))
#         copyfile("root.layout",
#         "../develop_repository/layout_file/root.layout")
#         os.chdir("..")  # もとのディレクトリに戻る

#     def prompt_key(self, prompt):
#         NO_PROMPT = False
#         if NO_PROMPT:
#             print("\n" + prompt)
#             return
#         inp = False
#         while inp != "":
#             try:
#               inp = input("\n{} -- press any key to continue".format(prompt))
#             except Exception:
#                 pass


# 2024.6.26 nosho クラス変数定義 基本的には# demo2/develop_repositoryからのpath
# ↓不要 2025.02.26
# step_name = ""  # demo2からのpath
# layout_path = "../owner_ecu01/root.layout"
# link_dir_path = "."
# signing_key = None
# verification_keys = None
# # 2024.10.04 nosho inspect検証でも使えるように追記
# inspect = False
# # 2025.01.29 nosho メンバー追加
# # layout_gpg_keyid = None
# # layout_gpg_use_default = False
# # owner_gpg_home = None
# # link_gpg_keyid = None
# # link_gpg_use_default = False
# # link_gpg_home = None
# # base_path = None
# compact_json = False
# record_environment = False
# use_dsse = True
# timeout = in_toto.settings.LINK_CMD_EXEC_TIMEOUT


# 2024.01.29 リファクタリング追加
def execute_step(
    step_name,    # in_toto_verifyでの命名
    layout_path,    # 元layoutだがlayout型の変数名と被るため_pathと命名
    layout_gpg_keyid=None,  # in_toto_verifyの引数↓ linkと変数名が被るためlayout_から始める
    layout_gpg_home=None,
    verification_keys=None,
    link_dir_path=".",  # 取得するメタデータの格納先パス
    record_streams=True,   # in_toto_runの引数↓
    # gpg=None,  # 追記Ok # layoutと変数名が被るためlink_から始める
    gpg_keyid=None,        # 2025.04.02 nosho
    gpg_use_default=False,      # 2025.04.02 nosho
    gpg_home=None,
    exclude_patterns=None,
    base_path=None,
    compact_json=False,
    record_environment=False,
    normalize_line_endings=False,
    lstrip_paths=None,
    metadata_directory=None,  # 作成するメタデータの格納先パス
    use_dsse=False,
    timeout=in_toto.settings.LINK_CMD_EXEC_TIMEOUT,
    signer=None,      # 2025.04.02 nosho
    # signing_key=None,    # path状態の署名鍵情報
    inspect=False,
    # arg_password=None,          # 2025.04.02 nosho
):
    """
    Stepを実行する

    Arguments:
        step_name
            検証対象のStep名 or Inspectionのユニークな名前
        layout path
            layout fileのパス
        layout_gpg_keyid=None,(optional)
            Layout fileの署名検証に使用されるローカルの gpg 鍵を識別するための keyid
        layout_gpg_home=None,(optional)
            gpg のホームディレクトリへのパス
        verification_keys
            Layout fileの署名検証をするための securesystemslib用の鍵
        link_dir_path
            取得するメタデータの格納先パス
        record_streams=False,(optional)
            リンクコマンドの標準出力と標準エラーを、コマンドの実行中に表示するだけでなく、リンクメタデータに記録するかどうかを示すbool値
        ✗gpg=None,(optional)
            結果のリンクメタデータに署名するために gpg 鍵を利用するための鍵情報
        gpg_keyid (optional):
            結果のリンクメタデータに署名するためのローカル gpg 鍵を識別するための keyid.
        gpg_use_default (optional):
            果のリンクメタデータへの署名にデフォルトの gpg 鍵を使うかどうかを示す boolean
        gpg_home=None,(optional)
            gpg のホームディレクトリへのパス
        exclude_patterns=None,(optional)
            アーティファクトとして記録される特定のファイルを除外するためのファイル名パターンのリスト
            ["*.link*", ".git", "*.pyc", "*~"]
        base_path=None,(optional)
            アーティファクトを記録する相対パス
        compact_json=False,(optional)
            結果のリンクメタデータを メタデータを最もコンパクトな JSON 表現で記述するかどうかを示すboolean
        record_environment=False,(optional)
            結果のリンクメタデータに環境に関する情報を追加するかどうかを示す boolean
        normalize_line_endings=False,(optional)
            クロスプラットフォーム対応のために、ハッシュ化する前にアーティファクトの行末を正規化するかどうかを示す boolean
        lstrip_paths=None,(optional)
            結果のリンクメタデータに格納する前に、アーティファクトのパスの左側を削除するために使用するパスのリスト
        metadata_directory=None,(optional)
            結果のリンクメタデータ・ファイルを書き込むディレクトリ・パス
        use_dsse=False,(optional)
            メタデータの生成に DSSE を使用するかどうかを示すboolean
        timeout
            コマンドの最大タイムアウトを秒単位で示す整数
        signer (optional):
            結果のリンクメタデータに署名するための securesystemslib Signer インスタンス。
        ✗signing_key
            結果のリンクメタデータに署名するための securesystemslib用の鍵のパス
        inspect
            Step or Inspectionのどちらを実行するかのbool値
        ✗arg_password
            結果のリンクメタデータに署名するための鍵（signing_key）が暗号化されている場合のパスワード情報

    Raises:
        securesystemslib.exceptions.FormatError:
            Passed arguments are malformed.

        OSError: Cannot change to base path directory.

        securesystemslib.exceptions.StorageError: Cannot hash artifacts.

        PrefixError:
            Left-stripping artifact paths results in non-unique dict keys.

        subprocess.TimeoutExpired: Link command times out.

        IOError, FileNotFoundError, NotADirectoryError, PermissionError:
        Cannot write link metadata.

        securesystemslib.exceptions.CryptoError, \
            securesystemslib.exceptions.UnsupportedAlgorithmError:
            Signing errors.

        ValueError, OSError, securesystemslib._gpg.exceptions.CommandError, \
            securesystemslib._gpg.exceptions.KeyNotFoundError:
            gpg signing errors.
    Returns:
        結果の値（0）

    """
    # 2025.03.31 nosho 必須引数チェック →main() のargparceで実装済み
    # try:
    #     _check_str(step_name)
    #     _check_str(layout_path)
    # except FormatError as e:
    #     print(e)
    #     param_msg.usage()
    #     sys.exit(1)

    # # ▲2025.02.25 nosho 引数チェック（レビュー記録表_20250218.xlsx L55-1）
    # if not (layout_gpg_keyid or verification_keys):
    #     print(param_msg.ER_LAYOUT_KEY)
    #     param_msg.usage()
    #     sys.exit(1)

    # # ▲2025.02.25 nosho msgの見直し（レビュー記録表_20250218.xlsx L54-1）
    # if not inspect:
    #     # msg文作成
    #     msg = "Step " + step_name

    #     # 署名鍵のチェックとロード(Stepでは署名鍵が必須のため)
    #     # ▲2025.02.25 nosho 引数チェック（レビュー記録表_20250218.xlsx L55-2）
    #     if sum([bool(gpg), bool(signing_key)]) != 1:
    #         print(param_msg.ER_LINK_KEY)
    #         param_msg.usage()
    #         sys.exit(1)
    # else:
    #     msg = "Inspection " + step_name
    # print(param_msg.STEP_ICON, msg, param_msg.START)

    # Layout file検証
    print(param_msg.LAYOUT_START)

    # ▲2025.02.24 nosho 公式オプション引数の機能は保持 （レビュー記録表_20250218.xlsx L70-2）
    layout = _verify_layout(
        layout_path,
        verification_keys,
        layout_gpg_keyid,
        layout_gpg_home,
    )

    # 署名鍵が暗号化されている場合のパスワードをプロンプトから受け取るための設定
    # ▲arg_passwordは3つの型（str, bool, NoneType）を持つため条件分岐を実装
    # if arg_password is not None:
    #     password, prompt = parse_password_and_prompt_args(arg_password)
    # else:
    #     password = None
    #     prompt = False

    # # If `--gpg` was set without argument it has the value `True` and
    # # we will try to sign with the default key
    # gpg_use_default = gpg is True

    # # Otherwise we interpret it as actual keyid
    # gpg_keyid = None
    # if gpg is not True:
    #     gpg_keyid = gpg

    # ▲今回Layoutからcommand情報を直接取得するため、command情報がない場合の処理は不要
    # # ▲If no_command is specified run in_toto_run without executing a command
    # ▲if args.no_command:
    # ▲    args.link_cmd = []

    # ▲elif not args.link_cmd:  # pragma: no branch
    # ▲    parser.print_usage()
    # ▲    parser.error(
    # ▲        "No command specified."
    # ▲        " Please specify (or use the --no-command option)"
    # ▲    )

    # try:
    # We load the key here because it might prompt the user for a password in
    # case the key is encrypted.Something that should not happen in the lib
    # signer = None
    # if signing_key:
    #     if prompt:
    #         password = getpass()

    #     if password is not None:
    #         password = password.encode()

    #     signer = load_crypto_signer_from_pkcs8_file(
    #         signing_key, password
    #     )

    # ▲以下in_toto_run.py > main()のL301以降, runlib.in_toto_run()に相当する
    # ▲2025.02.25 nosho 引数チェック（レビュー記録表_20250218.xlsx L55-3）
    if signer:
        try:
            _check_signer(signer)
        except ValueError as e:
            print(e)
            print(param_msg.ER_SIGNER)
            sys.exit(1)

    if gpg_keyid:
        try:
            _check_hex(gpg_keyid)
        except FormatError as e:
            print(e)
            print(param_msg.ERROR, "gpg_keyid", param_msg.ER_STR)
            sys.exit(1)

    if exclude_patterns:
        try:
            _check_str_list(exclude_patterns)
        except FormatError as e:
            print(e)
            print(param_msg.ERROR, "exclude_patterns", param_msg.ER_LIST)
            sys.exit(1)

    if base_path:
        try:
            _check_str(base_path)
        except FormatError as e:
            print(e)
            print(param_msg.ERROR, "base_path", param_msg.ER_STR)
            sys.exit(1)

    if metadata_directory:
        try:
            _check_str(metadata_directory)
        except FormatError as e:
            print(e)
            print(param_msg.ERROR, "metadata_directory", param_msg.ER_STR)
            sys.exit(1)

    # ▲2025.02.25 nosho 引数チェック（レビュー記録表_20250218.xlsx L55-4）
    # materials検証
    print(param_msg.VERIFY_MATERIALS_START)
    # ▲2025.02.24 nosho 公式オプション引数の機能は保持 引数変更
    layout_step, materials_dict = _verify_step_materials(
        step_name,
        layout,
        inspect,
        link_dir_path,
        # ▲2025.02.25 nosho 公式オプション引数の機能は保持 （レビュー記録表_20250218.xlsx L70-4）
        exclude_patterns,
        base_path,
        normalize_line_endings,
        lstrip_paths,
    )

    # command実行
    print(param_msg.COMMAND_START)
    # 対象のStep情報からcommandの情報を取得する
    # ▲2025.02.25 nosho cmd命名規則を揃える（レビュー記録表_20250218.xlsx L69-③）
    # ▲2025.02.26 nosho 引数チェック（レビュー記録表_20250218.xlsx L55-6）
    if not inspect:
        # Stepのcommand情報取得
        link_cmd_args = layout_step.expected_command
    else:
        # Inspectionのcommand情報取得
        link_cmd_args = layout_step.run

    # ▲2025.02.26 nosho 引数チェック（レビュー記録表_20250218.xlsx L55-5）
    byproducts = _exeute_cmd(
        link_cmd_args,
        # ▲2025.02.25 nosho 公式オプション引数の機能は保持 （レビュー記録表_20250218.xlsx L70-5）
        record_streams,
        timeout,
    )

    # products検証
    # ▲2025.02.26 nosho 引数チェック（レビュー記録表_20250218.xlsx L55-7）
    print(param_msg.VERIFY_PRODUCTS_START)
    products_dict = _verify_step_products(
        layout_step,
        materials_dict,
        # ▲2025.02.25 nosho 公式オプション引数の機能は保持 （レビュー記録表_20250218.xlsx L70-4）
        exclude_patterns,
        base_path,
        normalize_line_endings,
        lstrip_paths,
    )

    # Link metadata作成
    print(param_msg.CREATE_LINK_START)
    # ▲2025.02.25 nosho cmd命名規則を揃える（レビュー記録表_20250218.xlsx L69-③）
    # ▲runlib.in_toto_run() L576以降同じ処理（レビュー記録表_20250218.xlsx L55-8）
    _create_link(
        step_name,
        materials_dict,
        products_dict,
        link_cmd_args,
        gpg_keyid=gpg_keyid,
        gpg_use_default=gpg_use_default,
        gpg_home=gpg_home,
        compact_json=compact_json,
        record_environment=record_environment,
        metadata_directory=metadata_directory,
        use_dsse=use_dsse,
        signer=signer,
        byproducts=byproducts,
    )

    # except Exception:  # pylint: disable=broad-exception-caught
    #     # ▲LOG.error("(in-toto-run) %s: %s", type(e).__name__, e)
    #     print(">>   「", msg, "」の失敗")
    #     sys.exit(1)

    # # ▲2025.02.25 nosho msgの見直し（レビュー記録表_20250218.xlsx L54-1）
    # print(param_msg.STEP_ICON, msg, param_msg.END)
    return 0


def _verify_layout(
    layout_path,
    verification_keys=None,
    gpg_keyid=None,
    gpg_home=None,
):
    """
    Layout fileを検証する

    Arguments:
        layout path
            layout fileのパス
        layout_gpg_keyid=None,(Option)
            Layout fileの署名検証に使用されるローカルの gpg 鍵を識別するための keyid
        layout_gpg_home=None,(Option)
            gpg のホームディレクトリへのパス
    Raises:
        SignatureVerificationError
        TimeExpirationError

    Returns:
        Layout file(layout型)

    """
    # Layout fileのロード
    metadata = Metadata.load(layout_path)

    # Layout fileの公開鍵をロード
    # ▲2024.6.21 nosho Layout file検証の関数を使わないように変更
    # ▲2024.11.06 in-totov3.0.0に合わせて変更
    layout_key_dict = {}

    # ▲2025.02.24 nosho 公式オプション引数の機能は保持（レビュー記録表_20250218.xlsx L70-2）
    #  gpg鍵用の処理
    if gpg_keyid is not None:
        layout_key_dict.update(
            gpg_interface.export_pubkeys(gpg_keyid, homedir=gpg_home)
        )
    # ▲2025.02.24 nosho 公式オプション引数の機能は保持（レビュー記録表_20250218.xlsx L70-2）
    # gpg以外の鍵用の処理
    if verification_keys:
        for path in verification_keys:
            # ▲layout_key_dict.update(
            key = load_public_key_from_file(path)
            # ▲[self.verification_keys]   # 鍵のfile pathはlist型 →str型
            #     ▲verification_keys
            # ▲)
            layout_key_dict[key["keyid"]] = key

    try:
        # Layout fileの署名検証
        verifylib.verify_metadata_signatures(metadata, layout_key_dict)

        # Layout fileの有効期限検証
        layout = metadata.get_payload()
        verifylib.verify_layout_expiration(layout)
    except SignatureVerificationError:
        print(param_msg.ER_LAYOUT_SIG)
        sys.exit(1)
    except LayoutExpiredError:
        print(param_msg.ER_LAYOUT_DATE)
        sys.exit(1)

    print(param_msg.LAYOUT_COMPLETED)

    return layout


def _verify_step_materials(
        step_name,
        layout,
        inspect=False,
        link_dir_path=".",
        exclude_patterns=None,
        base_path=None,
        normalize_line_endings=False,
        lstrip_paths=None,
        # ▲2025.02.25 nosho 引数チェック（レビュー記録表_20250218.xlsx L55-2）
        # signing_key=None,
        # gpg_keyid=None
):

    """
    materials検証を実行する

    Arguments:
        step_name
            実行するStepの名前
        layout
            Layout fileデータ（Layout型）
        inspect
            Step or Inspectionのどちらを実行するかのbool値
        exclude_patterns=None,(Option)
            アーティファクトとして記録される特定のファイルを除外するためのファイル名パターンのリスト
            ["*.link*", ".git", "*.pyc", "*~"]
        base_path=None,(Option)
            アーティファクトを記録する相対パス
        normalize_line_endings=False,(Option)
            クロスプラットフォーム対応のために、ハッシュ化する前にアーティファクトの行末を正規化するかどうかを示す boolean
        lstrip_paths=None,(Option)
            結果のリンクメタデータに格納する前に、アーティファクトのパスの左側を削除するために使用するパスのリスト
        link_dir_path
            取得するメタデータの格納先パス

    Raises:
        RuleVerificationError
        FormatError
    Returns:
        materials_dict
            検証済みmaterials情報（ファイル名とハッシュの辞書）


    """
    # ▲2025.2.10 nosho Option引数のデータ型チェック
    # ▲2025.02.19 nosho 引数の無効値判定はしない（レビュー記録表_20250218.xlsx L62）
    # ▲if link_dir_path:
    # ▲    runlib._check_str(link_dir_path)

    # layout fileからStep/Inspectionの情報を取得する
    # ▲2025.02.19 nosho msgの見直し（レビュー記録表_20250218.xlsx L54）
    # ▲msg = step_name + " Step"
    # ▲print(msg, "情報をLayout fileから取得")
    try:
        if not inspect:
            # ▲2025.02.24 nosho 引数チェック（レビュー記録表_20250218.xlsx L70-3）
            # ▲2025.02.26 nosho 引数チェック（レビュー記録表_20250218.xlsx L55-2）
            # ▲if not signing_key:
            # ▲    exit("署名鍵を指定してください")
            # ▲if sum([bool(gpg_keyid), bool(signing_key)]) != 1:
            # ▲    sys.exit("検証中止: Link metadataの署名鍵を指定してください")

            # ★Test★　指定したStepがLayout fileにない場合の挙動確認
            name_list = list(step.name for step in layout.steps)
            index = name_list.index(step_name)
            layout_step = layout.steps[index]
        else:
            name_list = list(step.name for step in layout.inspect)
            index = name_list.index(step_name)
            layout_step = layout.inspect[index]

    except ValueError:
        print(param_msg.ER_NO_STEP, step_name, param_msg.ER_NO)
        sys.exit(1)

    # Stepの処理(シーケンス図2.4)
    # materials情報を取得（検証で扱いやすい形に変換、辞書型のリストを作成）
    materials_rule_list = step_verify.get_rule_list(layout_step, "materials")
    # materials_item_list = set(step_verify.get_item_list(materials_rule_list))

    # ▲2025.02.10 nosho materials情報を格納するための辞書
    materials_dict = {}
    # ▲2025.02.26 nosho products検証と処理の流れを統一させる（レビュー記録表_20250218.xlsx L64）
    artifacts_list = []
    artifact_queue = set()

    # ▲2025.2.10 nosho 以下step_verify.verify_step_materials()の中身
    # ▲2024.7.30 in_toto_match_products()を利用する方向で修正
    # ▲2025.02.26 nosho chain_link_dictはどこにも利用されていないため削除
    # ▲2025.03.25 nosho 元のin-totoの関数をそのまま流用したいため復活
    chain_link_dict = {}

    # ▲items = set(item_list)
    # # ▲print("items", items)
    verifylib.RULE_TRACE.clear()
    verifylib.RULE_TRACE["source_name"] = layout_step.name
    verifylib.RULE_TRACE["source_type"] = "materials"
    verifylib.RULE_TRACE["materials"] = list(materials_dict)
    verifylib.RULE_TRACE["products"] = []
    verifylib.RULE_TRACE["trace"] = []

    try:
        for rule in materials_rule_list:
            # ▲2025.2.10 nosho verifylib.verify_item_rules()に倣い変数設定
            _type = rule["rule_type"]
            pattern = rule["pattern"]

            # ▲2025.02.26 nosho products検証と処理の流れを統一させる
            consumed = set()
            # 2025.02.21 nosho artifacts_listを初期化（レビュー記録表_20250218.xlsx L64）
            artifacts_list.clear()

            # ▲if rule["rule_type"] == "match":
            if _type == "match":
                # matchルールで指定されたStepのLink metadataを取得
                # ★Test★　指定したStepがLayout fileにない場合の挙動確認
                match_step_name = rule["dest_name"]
                # ▲matchのStep名をkeyにLayout fileからStep情報を取得
                try:
                    name_list = list(step.name for step in layout.steps)
                    index = name_list.index(match_step_name)
                    match_step_data = layout.steps[index]
                # except ValueError:
                    # print(param_msg.ERROR, match_step_name,
                    #       param_msg.ER_NO_STEP)
                #     # sys.exit(1)

                    # matchルールで指定されたStepの公開鍵を取得
                    # ▲2024.7.30 公開鍵を取得
                    authorized_keyid = str(match_step_data.pubkeys[0])
                    authorized_key = layout.keys.get(authorized_keyid)

                    # ▲2024.7.30 引数を変更layout→authorized_keyの公開鍵へ
                    match_link_dict = step_verify.verify_chain_link(
                        match_step_data,
                        # layout,
                        authorized_key,
                        link_dir_path
                        )

                    # ▲Step名に紐づくLink metadataデータ（辞書）
                    # ▲2025.02.26 nosho chain_link_dictはどこにも利用されていないため削除
                    # ▲2025.03.25 nosho 元のin-totoの関数をそのまま流用したいため復活
                    chain_link_dict[match_step_name] = match_link_dict
                except ValueError:
                    print(param_msg.WARN_4, match_step_name, param_msg.ER_NO)
                except FileNotFoundError:
                    pass
                # ▲2025.2.10 nosho MATCHで指定されたファイルのハッシュ計算
                # ▲2025.02.19 nosho ハッシュ計算は公式関数利用（レビュー記録表_20250218.xlsx L64）
                # ▲product_hash = step_verify.hash_artifact(pattern)
                artifacts_list.append(pattern)
                material_hash = record_artifacts_as_dict(
                    artifacts_list,
                    exclude_patterns=exclude_patterns,
                    base_path=base_path,
                    follow_symlink_dirs=True,
                    normalize_line_endings=normalize_line_endings,
                    lstrip_paths=lstrip_paths,
                )

                # 2025.03.25 nosho 元のmatchルール検証関数を利用するための準備
                artifact_queue.update(set(material_hash.keys()))
                # materials_item = set(material_hash.keys())

                # 計算したハッシュとLink metadataのハッシュを比較(Linkオブジェクトを利用しない)
                # consumed = step_verify.verify_match_artifacts_rule(
                #     rule, material_hash, match_link_dict,
                # )
                # 2025.03.26 nosho MATCHルールのファイルが存在市内場合の処理
                if not material_hash.keys():
                    print(param_msg.WARN_1, _type,  pattern,
                          param_msg.NO_EXIST)
                    artifact_queue.update(set([pattern]))
                    continue

                consumed = step_verify.verify_match_rule_with_alerts(
                    rule, artifact_queue, material_hash, chain_link_dict,
                )
                # 2025.3.25 nosho matchルール検証の関数内に警告文を実装
                # if not consumed:
                # print(param_msg.WAR_FAIL_1, _type, pattern,
                #       param_msg.WAR_FAIL_2)

                # ▲2025.02.10 nosho Link metadata作成用にmaterials情報を作成
                materials_dict.update(material_hash)

            # ▲2025.2.10 nosho materials検証はmatchとdisallowルールのみ検証
            # ▲# 7.31 matchルール以外のルールの処理を追記
            # ▲elif rule["rule_type"]=="create" or rule["rule_type"]=="modify":
            # ▲    print("materialsに", rule["rule_type"], "は存在しないためスキップ")
            # ▲    continue

            # ▲elif rule["rule_type"]=="delete"or rule["rule_type"]=="require":
            # ▲    if os.path.exists(rule["pattern"]):
            # ▲        consumed = set([rule["pattern"]])
            # ▲        print("delete.consumed", consumed)
            # ▲    else:
            # ▲        raise FileNotFoundError(
            # ▲            "Step実行に必要なファイルが存在しません"
            # ▲        )
            # ▲elif rule["rule_type"] == "allow":
            # ▲    if os.path.exists(rule["pattern"]):
            # ▲        consumed = set([rule["pattern"]])
            # ▲    else:
            # ▲        print("指定されたファイルが存在しません")

            elif _type == "allow":
                artifacts_list.append(pattern)
                # ハッシュ計算なし →2025.03.18 nohso　あり（）仕様は変更しない
                # material_hash = step_verify.record_artifacts_as_dict_no_hash(
                material_hash = record_artifacts_as_dict(
                    artifacts_list,
                    exclude_patterns=exclude_patterns,
                    base_path=base_path,
                    follow_symlink_dirs=True,
                    normalize_line_endings=normalize_line_endings,
                    lstrip_paths=lstrip_paths,
                    )

                artifact_queue.update(set(material_hash.keys()))

                consumed = verifylib.verify_allow_rule(pattern, artifact_queue)
                materials_dict.update(material_hash)

            elif _type == "disallow":
                # ▲2025.2.10 nosho disallowルール検証の関数利用
                verifylib.verify_disallow_rule(pattern, artifact_queue)
                # ▲filtered_artifacts = fnmatch.filter(items, rule["pattern"])

                # ▲if filtered_artifacts:
                # ▲    print("consumed", consumed)
                # ▲    print("items(item_list)", items)
                # ▲    raise RuleVerificationError(
                # ▲        "materialsのファイルリストに意図しないファイルが存在する"
                # ▲    )

            elif _type == "require":
                artifacts_list.append(pattern)
                # ハッシュ計算なし →2025.03.18 nohso　あり（）仕様は変更しない
                # material_hash = step_verify.record_artifacts_as_dict_no_hash(
                material_hash = record_artifacts_as_dict(
                    artifacts_list,
                    exclude_patterns=exclude_patterns,
                    base_path=base_path,
                    follow_symlink_dirs=True,
                    normalize_line_endings=normalize_line_endings,
                    lstrip_paths=lstrip_paths,
                    )

                artifact_queue.update(set(material_hash.keys()))

                verifylib.verify_require_rule(pattern, artifact_queue)
                materials_dict.update(material_hash)

            # ▲2025.02.26 nosho products検証と処理の流れを統一させる
            elif _type in {"create", "delete", "modify"}:
                artifact_queue.update(set([pattern]))
                print(param_msg.WARN_2, _type, param_msg.FAIL_RULE)
            # else:   # pragma: no cover (unreachable)
            #     raise securesystemslib.exceptions.FormatError(
            #         "Invaldid rule type '{}'.".format(_type)
            #     )

            artifact_queue -= consumed

            # Appendrule and copy of queue to global info for aricherrormessage
            verifylib.RULE_TRACE["trace"].append(
                {"rule": rule, "queue": list(artifact_queue)}
            )
    except RuleVerificationError:
        print(param_msg.ERROR, param_msg.ER_RULE)
        if _type == "require":
            print(param_msg.ER_MATERIALS, "[", _type, pattern,
                  param_msg.NO_EXIST)
        # else:
        #     print(param_msg.ER_MATERIALS, artifacts_queue,
        #           param_msg.ER_YES)
        # print(param_msg.ER_RULE_MSG, materials_item_list)
        # raise RuleVerificationError
        sys.exit(1)
    # except step_verify.WritingError:
    #     print(param_msg.ERROR, "materialsに", _type, param_msg.ER_EXIST)
    #     sys.exit(1)
    # except Exception as e:
    #     print(e, "要確認：なんのエラーかチェック")
    #     sys.exit(1)

    print(param_msg.VERIFY_MATERIALS_COMPLETED)

    return layout_step, materials_dict


def _exeute_cmd(
    link_cmd_args,
    record_streams=True,
    timeout=in_toto.settings.LINK_CMD_EXEC_TIMEOUT,
):
    """
    commandを実行する

    Arguments:
        link_cmd_args
            command情報（list）
        record_environment=False,(Option)
            結果のリンクメタデータに環境に関する情報を追加するかどうかを示す boolean
        timeout
            コマンドの最大タイムアウトを秒単位で示す整数

    Raises:
        subprocess.TimeoutExpired: Link command times out.
        BadReturnValueError: コマンド実行が失敗した場合のエラー

    Returns:
        byproducts
            実行結果の副産物（stdout,etderr,return-value）

    """
    # try:
    if link_cmd_args:
        _check_str_list(link_cmd_args)
        byproducts = execute_link(link_cmd_args, record_streams, timeout)

        # ▲仕様追加：command実行時のエラー
        if byproducts["stderr"]:
            raise BadReturnValueError(param_msg.ER_EXCUTE_CMD)
    else:
        byproducts = {}

    # except BadReturnValueError as e:
    #     print(e)
    #     sys.exit(1)
    print(param_msg.COMMAND_COMPLETED)

    return byproducts


def _verify_step_products(
        layout_step,
        materials_dict,
        # 2025.02.25 nosho 公式オプション引数の機能は保持 （レビュー記録表_20250218.xlsx L70-4）
        exclude_patterns=None,
        base_path=None,
        normalize_line_endings=False,
        lstrip_paths=None,
):
    """
    products検証を実行する
    verifylib.py > verify_item_rules()をベースに作成

    Arguments:
        layout_step
            実行するStepのLayout file情報
        materials_dict
            実行するStepのmaterials情報（ファイル名とハッシュの辞書）
        exclude_patterns=None,(Option)
            アーティファクトとして記録される特定のファイルを除外するためのファイル名パターンのリスト
            ["*.link*", ".git", "*.pyc", "*~"]
        base_path=None,(Option)
            アーティファクトを記録する相対パス
        normalize_line_endings=False,(Option)
            クロスプラットフォーム対応のために、ハッシュ化する前にアーティファクトの行末を正規化するかどうかを示す boolean
        lstrip_paths=None,(Option)
            結果のリンクメタデータに格納する前に、アーティファクトのパスの左側を削除するために使用するパスのリスト

    Raises:
        RuleVerificationError
        FormatError
    Returns:
        products_dict
            検証済みProducts情報（ファイル名とハッシュの辞書）

    """
    # products情報を取得（検証で扱いやすい形に変換、辞書型のリストを作成）
    products_rule_list = step_verify.get_rule_list(layout_step, "products")
    # ★Test★　deleteを指定した場合の挙動のテスト必要
    # products_item_list = set(step_verify.get_item_list(products_rule_list))

    # ▲2025.02.20 nosho materialsのファイル名のみの情報を取得
    # materials情報との比較検証が必要なためmaterialsデータを設定
    materials_paths = set(materials_dict.keys())
    products_paths = set()

    products_dict = {}
    # ▲2025.02.19 nosho ハッシュ計算は公式関数利用（レビュー記録表_20250218.xlsx L64）
    artifacts_list = []
    artifact_queue = set()

    # 2025.02.27 nosho エラー出力時のメッセージ用の処理
    # この処理がなければ、verify_disallow_rule()内RuleVerificationErrorのraise文
    # で呼び出す関数で_get_artifact_rule_traceback()エラーになる
    # Reset and re-populate rule traceback info dict for a rich error message
    verifylib.RULE_TRACE.clear()
    verifylib.RULE_TRACE["source_name"] = layout_step.name
    verifylib.RULE_TRACE["source_type"] = "products"
    verifylib.RULE_TRACE["materials"] = list(materials_dict)
    verifylib.RULE_TRACE["products"] = list(products_dict)
    verifylib.RULE_TRACE["trace"] = []

    try:
        for rule in products_rule_list:
            # ▲2025.2.10 nosho verifylib.verify_item_rules()に倣い変数設定
            _type = rule["rule_type"]
            pattern = rule["pattern"]

            consumed = set()

            # ▲2025.02.21 nosho artifacts_listを初期化（レビュー記録表_20250218.xlsx L64）
            artifacts_list.clear()

            if _type == "create":
                # アーティファクトをハッシュ化
                # ▲product_hash = step_verify.hash_artifact(pattern)
                # ▲2025.02.19 nosho ハッシュ計算は公式関数利用（レビュー記録表_20250218.xlsx L64）
                artifacts_list.append(pattern)
                product_hash = record_artifacts_as_dict(
                    artifacts_list,
                    exclude_patterns=exclude_patterns,
                    base_path=base_path,
                    follow_symlink_dirs=True,
                    normalize_line_endings=normalize_line_endings,
                    lstrip_paths=lstrip_paths,
                )
                products_paths = set(product_hash.keys())
                artifact_queue.update(set(product_hash.keys()))

                consumed = verifylib.verify_create_rule(
                    pattern, artifact_queue, materials_paths, products_paths
                )
                if not consumed:
                    print(param_msg.WARN_1, _type, pattern, param_msg.NO_EXIST)
                    artifact_queue.update(set([pattern]))
                    continue
                # productsの辞書にハッシュを追加
                products_dict.update(product_hash)

            elif _type == "delete":
                artifacts_list.append(pattern)
                product_hash = record_artifacts_as_dict(
                    artifacts_list,
                    exclude_patterns=exclude_patterns,
                    base_path=base_path,
                    follow_symlink_dirs=True,
                    normalize_line_endings=normalize_line_endings,
                    lstrip_paths=lstrip_paths,
                )
                products_paths = set(product_hash.keys())
                artifact_queue.update(set(product_hash.keys()))

                consumed = verifylib.verify_delete_rule(
                    pattern, artifact_queue, materials_paths, products_paths
                )
                if not consumed:
                    print(param_msg.WARN_1, _type, pattern, param_msg.EXIST)

            elif _type == "modify":
                # アーティファクトをハッシュ化
                # ▲product_hash = step_verify.hash_artifact(pattern)
                # ▲2025.02.19 nosho ハッシュ計算は公式関数利用（レビュー記録表_20250218.xlsx L64）
                artifacts_list.append(pattern)
                product_hash = record_artifacts_as_dict(
                    artifacts_list,
                    exclude_patterns=exclude_patterns,
                    base_path=base_path,
                    follow_symlink_dirs=True,
                    normalize_line_endings=normalize_line_endings,
                    lstrip_paths=lstrip_paths,
                )
                artifact_queue.update(set(product_hash.keys()))
                # print("artifacts_queue", artifacts_queue)
                # print("product_hash", product_hash)
                # print("materials_dict", materials_dict)

                # ▲2025.03.25 nosho msg仕様追加に伴い呼び出す関数変更
                # ▲consumed = verifylib.verify_modify_rule(
                # ▲pattern, products_item_list, materials_dict, product_hash
                # ▲)
                consumed = step_verify.verify_modify_rule_with_alerts(
                    pattern, artifact_queue, materials_dict, product_hash
                )
                # ▲if not consumed:
                # ▲print(param_msg.WARN_1, _type,pattern,param_msg.WARN_FAIL_6)

                # productsの辞書にハッシュを追加
                products_dict.update(product_hash)

            elif _type == "allow":
                # アーティファクトをハッシュ化
                # ▲product_hash = step_verify.hash_artifact(pattern)
                # ▲2025.02.19 nosho ハッシュ計算は公式関数利用（レビュー記録表_20250218.xlsx L64）
                artifacts_list.append(pattern)
                product_hash = record_artifacts_as_dict(
                    artifacts_list,
                    exclude_patterns=exclude_patterns,
                    base_path=base_path,
                    follow_symlink_dirs=True,
                    normalize_line_endings=normalize_line_endings,
                    lstrip_paths=lstrip_paths,
                )
                artifact_queue.update(set(product_hash.keys()))

                consumed = verifylib.verify_allow_rule(pattern, artifact_queue)
                # productsの辞書にハッシュを追加
                products_dict.update(product_hash)

            elif _type == "disallow":
                verifylib.verify_disallow_rule(pattern, artifact_queue)

            elif _type == "require":
                # アーティファクトをハッシュ化
                # ▲product_hash = step_verify.hash_artifact(pattern)
                # ▲2025.02.19 nosho ハッシュ計算は公式関数利用（レビュー記録表_20250218.xlsx L64）
                artifacts_list.append(pattern)
                product_hash = record_artifacts_as_dict(
                    artifacts_list,
                    exclude_patterns=exclude_patterns,
                    base_path=base_path,
                    follow_symlink_dirs=True,
                    normalize_line_endings=normalize_line_endings,
                    lstrip_paths=lstrip_paths,
                )
                artifact_queue.update(set(product_hash.keys()))

                verifylib.verify_require_rule(pattern, artifact_queue)
                # productsの辞書にハッシュを追加
                products_dict.update(product_hash)

            elif _type == "match":
                artifact_queue.update(set([pattern]))
                print(param_msg.WARN_3, _type, param_msg.FAIL_RULE)

            # else:   # pragma: no cover (unreachable)
            #     raise securesystemslib.exceptions.FormatError(
            #         "Invaldid rule type '{}'.".format(_type)
            #     )

            artifact_queue -= consumed
            # Append rule and copy of queue to global info foraricherrormessage
            verifylib.RULE_TRACE["trace"].append(
                {"rule": rule, "queue": list(artifact_queue)}
            )

    except RuleVerificationError:
        print(param_msg.ERROR, param_msg.ER_RULE)
        if _type == "require":
            print(param_msg.ER_PRODUCTS, "[", _type, pattern,
                  param_msg.NO_EXIST)
        # else:
        #     print(param_msg.ER_PRODUCTS, artifacts_queue,
        #           param_msg.ER_YES)
        sys.exit(1)
    # except step_verify.WritingError:
    #     print(param_msg.ERROR, "productsに", _type, param_msg.ER_EXIST)
    #     sys.exit(1)
    # except Exception as e:
    #     print(e, "要確認：なんのエラーかチェック")
    #     sys.exit(1)

    print(param_msg.VERIFY_PRODUCTS_COMPLETED)

    return products_dict


def _create_link(
        name,
        materials_dict,
        products_dict,
        link_cmd_args,
        # record_streams=False,
        gpg_keyid=None,
        gpg_use_default=False,
        gpg_home=None,
        # exclude_patterns=None,
        # base_path=None,
        compact_json=False,
        record_environment=False,
        # normalize_line_endings=False,
        # lstrip_paths=None,
        metadata_directory=None,
        use_dsse=False,
        signer=None,
        # timeout=in_toto.settings.LINK_CMD_EXEC_TIMEOUT,
        byproducts={},
        ):
    """
    Link metadataを作成する
    runlib.py > in_toto_run()L576以降の処理をそのまま移植

    Arguments:
        name
            検証対象のStep名
        materials_dict,
            Link metadataに書き込むmaterials情報
        products_dict,
            Link metadataに書き込むproducts情報
        link_cmd_args,
            Link metadataに書き込むcommand情報
        gpg_keyid=None,(Option)
            結果のリンクメタデータに署名するために使用されるローカルの gpg 鍵を識別するための keyid
        gpg_use_default=False,(Option)
            結果のリンクメタデータへの署名にデフォルトの gpg 鍵を使うかどうかを示す boolean
        gpg_home=None,(Option)
            gpg のホームディレクトリへのパス
        compact_json=False,(Option)
            結果のリンクメタデータを メタデータを最もコンパクトな JSON 表現で記述するかどうかを示すboolean
        record_environment=False,(Option)
            結果のリンクメタデータに環境に関する情報を追加するかどうかを示す boolean
        metadata_directory=None,(Option)
            結果のリンクメタデータ・ファイルを書き込むディレクトリ・パス
        use_dsse=False,(Option)
            メタデータの生成に DSSE を使用するかどうかを示すboolean
        signer=None
            結果のリンクメタデータに署名するための securesystemslib Signer インスタンス
        byproducts
            実行結果の副産物（stdout,etderr,return-value）

    Raises:
        IOError, FileNotFoundError, NotADirectoryError, PermissionError:
        Cannot write link metadata.

        securesystemslib.exceptions.CryptoError, \
            securesystemslib.exceptions.UnsupportedAlgorithmError:
            Signing errors.

        ValueError, OSError, securesystemslib._gpg.exceptions.CommandError, \
            securesystemslib._gpg.exceptions.KeyNotFoundError:
            gpg signing errors.
    Returns:
        結果のLink metadata

    """
    environment = {}
    if record_environment:
        environment["workdir"] = os.getcwd().replace("\\", "/")

    link = in_toto.models.link.Link(
        name=name,
        materials=materials_dict,
        products=products_dict,
        command=link_cmd_args,
        byproducts=byproducts,
        environment=environment,
    )

    if use_dsse:
        # ▲LOG.info("Generating link metadata using DSSE...")
        link_metadata = Envelope.from_signable(link)
    else:
        # ▲LOG.info("Generating link metadata using Metablock...")
        link_metadata = Metablock(signed=link, compact_json=compact_json)

    if signer:
        # ▲LOG.info("Signing link metadata using passed signer...")
        pass

    elif gpg_keyid:
        signer = GPGSigner(keyid=gpg_keyid, homedir=gpg_home)

    elif gpg_use_default:
        signer = GPGSigner(keyid=None, homedir=gpg_home)

    # We need the signature's keyid to write the link to keyid infix'edfilename
    if signer:
        signature = link_metadata.create_signature(signer)
        signing_keyid = signature.keyid

        filename = FILENAME_FORMAT.format(step_name=name, keyid=signing_keyid)

        if metadata_directory is not None:
            filename = os.path.join(metadata_directory, filename)

        # ▲LOG.info("Storing link metadata to '%s'...", filename)
        link_metadata.dump(filename)
        print(param_msg.CREATE_LINK_COMPLETED)

    return link_metadata


def create_parser():
    parser = argparse.ArgumentParser(description="Stepを実行する")
    named_args = parser.add_argument_group("required named arguments")

    # 必須引数
    named_args.add_argument("-n", "--step-name", type=str, required=True,
                            metavar="<name>",
                            help=(
                                "実行したいStep名もしくはInspection名を指定。"
                                "Stepを実行する際はLink metadataの署名鍵を指定してください。"
                                "Inspectionを実行する際は--inspectを指定してください。"
                            ))
    named_args.add_argument("-l", "--layout", dest="layout_path", type=str,
                            required=True, metavar="<path>",
                            help="Layout fileのパス")

    # オプション引数
    # in_toto_verify に関連する引数
    named_args.add_argument("-lgpg", "--layout-gpg", nargs="+", metavar="<id>",
                            dest="layout_gpg_keyid",
                            help="Layout fileの署名検証用GPG鍵ID")
    parser.add_argument("-lgpg-home", "--layout-gpg-home", type=str,
                        dest="layout_gpg_home", metavar="<path>",
                        help="Layout fileの署名検証用GPG鍵のディレクトリパス")
    named_args.add_argument("--verification-keys", type=str, nargs="+",
                            dest="verification_keys", metavar="<path>",
                            help="Layout fileの署名検証用の鍵")

    # メタデータ取得に関する引数
    parser.add_argument("--link-dir", dest="link_dir",
                        type=str, metavar="<path>", default=".",
                        help="Layout fileの格納先パス（デフォルト: 現在のディレクトリ）")

    # in_toto_run に関連する引数
    parser.add_argument("-s", "--record-streams", dest="record_streams",
                        default=True, action="store_true",
                        help="標準入力・標準出力を記録する（デフォルト: True）")

    modified_gpg = GPG_KWARGS.copy()
    modified_gpg.update({"help": "結果のリンクメタデータに署名するためのGPG鍵ID"})
    parser.add_argument(*GPG_ARGS, **modified_gpg)

    modified_gpg_home = GPG_HOME_KWARGS.copy()
    modified_gpg_home.update({"help": "結果のリンクメタデータに署名するためのGPG鍵のディレクトリパス"})
    parser.add_argument(*GPG_HOME_ARGS, **modified_gpg_home)

    modified_signing_key = SIGNING_KEY_KWARGS.copy()
    modified_signing_key.update({"help": "結果のLink metadataの署名鍵のパス"})
    parser.add_argument(*SIGNING_KEY_ARGS, **modified_signing_key)

    # その他のオプション
    modified_exclude = EXCLUDE_KWARGS.copy()
    modified_exclude.update({
        "help": "Link metadataに記録される特定のファイルを除外するファイルのパターン"})
    parser.add_argument(*EXCLUDE_ARGS, **modified_exclude)

    modified_base_path = BASE_PATH_KWARGS.copy()
    modified_base_path.update({"help": "アーティファクトを記録する相対パス"})
    parser.add_argument(*BASE_PATH_ARGS, **modified_base_path)

    # parser.add_argument("-c", "--compact-json", action="store_true",    # 不要か
    #                     help="メタデータを最もコンパクトな JSON 表現で記述する")
    # parser.add_argument("-E", "--record-environment", action="store_true",
    #                     help="環境情報を記録する")　　　# 不要か
    # parser.add_argument("-Nl", "--normalize-line-endings",　　# 不要か
    # 　　　　　　　　　　action="store_true",
    #                     help="改行コードを統一する")

    modified_lstrip_path = LSTRIP_PATHS_KWARGS.copy()
    modified_lstrip_path.update({"help": "アーティファクトのパスの左側を削除するために使用するパス"})
    parser.add_argument(*LSTRIP_PATHS_ARGS, **modified_lstrip_path)

    modified_metadata_dir = METADATA_DIRECTORY_KWARGS.copy()
    modified_metadata_dir.update({"help": "結果のLink metadataの格納先パス"})
    parser.add_argument(*METADATA_DIRECTORY_ARGS, **modified_metadata_dir)

    modified_dsse = DSSE_KWARGS.copy()
    modified_dsse.update({"help": "メタデータの生成に DSSE を使用する"})
    parser.add_argument(*DSSE_ARGS, **modified_dsse)

    modified_timeout = RUN_TIMEOUT_KWARGS.copy()
    modified_timeout.update({"help": "コマンドの最大タイムアウト（秒単位）"})
    parser.add_argument(*RUN_TIMEOUT_ARGS, **modified_timeout)

    modified_password = KEY_PASSWORD_KWARGS.copy()
    modified_password.update({"help": "使用する鍵のパスワード（必要な場合のみ）"})
    parser.add_argument(*KEY_PASSWORD_ARGS, **modified_password)

    parser.add_argument("--inspect", action="store_true", help="inspectを実行する")

    title_case_action_groups(parser)
    sort_action_groups(parser)

    return parser


# 2025.03.31 nosho コマンドライン上で実行時にusageを追記
def main():
    # try:
    parser = create_parser()
    args = parser.parse_args()
    # except SystemExit as e:
    #     if e.code != 0:
    #         print("Invalid arguments provided.\n")
    #         parser.print_usage()
    #     sys.exit(e.code)
    # except Exception as e:
    #     print("except内")
    #     print(e)
    #     parser.print_usage()
    #     sys.exit(2)

    # print("main内")

    # in-toto-verify 引数チェック
    # ▲2025.02.25 nosho 引数チェック（レビュー記録表_20250218.xlsx L55-1）
    if not (args.layout_gpg_keyid or args.verification_keys):
        print(param_msg.ER_LAYOUT_KEY)
        parser.print_usage()
        # param_msg.usage()
        sys.exit(1)

    # in-toto-run
    # ▲2025.02.25 nosho msgの見直し（レビュー記録表_20250218.xlsx L54-1）
    if not args.inspect:
        # msg文作成
        msg = "Step " + args.step_name

        # 署名鍵のチェックとロード(Stepでは署名鍵が必須のため)
        # ▲2025.02.25 nosho 引数チェック（レビュー記録表_20250218.xlsx L55-2）
        if sum([bool(args.gpg), bool(args.signing_key)]) != 1:
            print(param_msg.ER_LINK_KEY)
            # param_msg.usage()
            parser.print_usage()
            sys.exit(1)
    else:
        msg = "Inspection " + args.step_name
    print(param_msg.STEP_ICON, msg, param_msg.START)

    password, prompt = parse_password_and_prompt_args(args)

    # If `--gpg` was set without argument it has the value `True` and
    # we will try to sign with the default key
    gpg_use_default = args.gpg is True

    # Otherwise we interpret it as actual keyid
    gpg_keyid = None
    if args.gpg is not True:
        gpg_keyid = args.gpg

    try:
        # We load the key here because it might prompt the user for apasswordin
        # case the key is encrypted. Something that should not happen inthelib.
        signer = None
        if args.signing_key:
            if prompt:
                password = getpass()

            if password is not None:
                password = password.encode()

            signer = load_crypto_signer_from_pkcs8_file(
                args.signing_key, password
            )

        # execute_step を実行
        execute_step(
            args.step_name,
            args.layout_path,
            layout_gpg_keyid=args.layout_gpg_keyid,
            layout_gpg_home=args.layout_gpg_home,
            verification_keys=args.verification_keys,
            link_dir_path=args.link_dir,
            record_streams=args.record_streams,
            # gpg=args.gpg,
            gpg_keyid=gpg_keyid,
            gpg_use_default=gpg_use_default,
            gpg_home=args.gpg_home,
            # signing_key=args.signing_key,
            signer=signer,
            exclude_patterns=args.exclude_patterns,
            base_path=args.base_path,
            lstrip_paths=args.lstrip_paths,
            metadata_directory=args.metadata_directory,
            use_dsse=args.use_dsse,
            timeout=args.run_timeout,
            inspect=args.inspect,
            # arg_password=args.password
        )
    except Exception as e:  # pylint: disable=broad-exception-caught
        # traceback.print_exc()
        print(param_msg.ERROR, e)
        # LOG.error("(in-toto-run) %s: %s", type(e).__name__, e)
        parser.print_usage()
        sys.exit(1)

    # ▲2025.02.25 nosho msgの見直し（レビュー記録表_20250218.xlsx L54-1）
    print(param_msg.STEP_ICON, msg, param_msg.END)
    sys.exit(0)


if __name__ == "__main__":
    main()
