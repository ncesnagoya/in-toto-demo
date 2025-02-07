"""
functionary.py
2024.06.24 nosho

Stepを実行するためのクラス
（実行時のカレントディレクトリ: demo2/）
<class>
    Functionary
    Client(未：必要であれば作成)
"""
from in_toto.models.metadata import Metadata
# 2024.11.06 in-totov3.0.0に合わせて変更
# from securesystemslib import interface
from in_toto.models._signer import (
    load_public_key_from_file,
    load_crypto_signer_from_pkcs8_file
    )
from in_toto import verifylib, runlib
import step_verify
import os
# import shlex
# import subprocess
# from shutil import copyfile
from in_toto.models.link import FILENAME_FORMAT
import in_toto.settings
from securesystemslib._gpg import functions as gpg_interface
import in_toto_run_step


def execute_step(
        step_name,  # demo2からのpath
        layoutfile_path,
        link_dir_path=".",
        func_privkey_path=None,
        owner_pubkey_path=None,
        # 2024.10.04 nosho inspect検証でも使えるように追記
        inspect=False,
        # 2025.01.29 nosho メンバー追加
        owner_gpg_keyid=None,
        owner_gpg_use_default=False,
        owner_gpg_home=None,
        func_gpg_keyid=None,
        func_gpg_use_default=False,
        func_gpg_home=None,
        base_path=None,
        compact_json=False,
        record_environment=False,
        use_dsse=True,
        timeout=in_toto.settings.LINK_CMD_EXEC_TIMEOUT,
):
    """
    
    """

    # Layout fileのロード
    print("Layout fileを取得")
    metadata = Metadata.load(layoutfile_path)

    # Layout fileの公開鍵をロード
    print("Layout fileの公開鍵をロード")
    layout_key_dict = {}

    # 署名検証鍵がない場合はWarning
    if not (owner_gpg_keyid or owner_pubkey_path):
        print("Warning⚠ Layout fileの署名検証鍵を指定してください",
              "(owner_pubkey_path or gpg_keyid)")

    # gpg鍵の場合
    if owner_gpg_keyid is not None:
        layout_key_dict.update(
            gpg_interface.export_pubkeys(
                owner_gpg_keyid,
                homedir=owner_gpg_home
            )
        )
    # rsa, ECDSA鍵などの場合
    if owner_pubkey_path:
        signer = load_public_key_from_file(
            owner_pubkey_path
        )
        layout_key_dict[signer["keyid"]] = signer

    # Layout fileの検証(署名, 有効期限)
    print("Layout fileの署名検証中")
    verifylib.verify_metadata_signatures(metadata, layout_key_dict)
    print("Layout fileの署名検証OK")

    # Layout fileの有効期限検証
    print("Layout fileの有効期限検証中")
    layout = metadata.get_payload()
    verifylib.verify_layout_expiration(layout)
    print("Layout fileの有効期限検証OK")

    # stepの検証〜Link metadatasa作成
    link_metadata = in_toto_run_step.in_toto_run_step(
        step_name,
        layout,
        # record_streams=True,
        privkey_path=func_privkey_path,
        gpg_keyid=func_gpg_keyid,
        gpg_use_default=func_gpg_use_default,
        gpg_home=func_gpg_home,
        # exclude_patterns=None,
        base_path=base_path,
        compact_json=compact_json,
        record_environment=record_environment,
        # normalize_line_endings=False,
        # lstrip_paths=None,
        metadata_directory=link_dir_path,
        use_dsse=use_dsse,
        timeout=timeout,
        inspect=inspect,
    )

    return link_metadata


class Functionary():
    """
    StepでFunctionaryが実行する処理

    <Arguments>
    step_name: 実行するStep名
    layoutfile_path: Layout fileのパス
    link_dir_path: link metadataのファイルパス
    func_privkey_path: Link metadataに署名するためのFunctionaryの鍵のファイルパス
    pro_pubkey_path: Project ownerの署名検証鍵のファイルパス

    <Return>

    <Exception>


    """
    # 6.26 nosho クラス変数定義 基本的には# demo2/develop_repositoryからのpath
    step_name = ""  # demo2からのpath
    layoutfile_path = "../owner_ecu01/root.layout"
    link_dir_path = "."
    func_privkey_path = None
    owner_pubkey_path = None
    # 10.04 nosho inspect検証でも使えるように追記
    inspect = False

    owner_gpg_keyid = None
    owner_gpg_use_default = False
    owner_gpg_home = None
    func_gpg_keyid = None
    func_gpg_use_default = False
    func_gpg_home = None
    base_path = None
    compact_json = False
    record_environment = False
    use_dsse = True
    timeout = in_toto.settings.LINK_CMD_EXEC_TIMEOUT

    # 10.04 nohso inspect追記
    def __init__(self, name, priv_key_path, inspect=False):
        self.step_name = name
        self.func_privkey_path = priv_key_path
        self.inspect = inspect

    # 10.04 nohso inspect追記
    def set_step(self, name, priv_key_path, inspect=False):
        self.step_name = name
        self.func_privkey_path = priv_key_path
        self.inspect = inspect

    def set_layout(self, layoutfile_path, pro_pubkey_path):
        self.layoutfile_path = layoutfile_path
        self.owner_pubkey_path = pro_pubkey_path

    def set_linkdir(self, link_dir_path):
        self.link_dir_path = link_dir_path

    def set_owner_key(self, owner_gpg_keyid,
                      owner_gpg_use_default, owner_gpg_home):
        self.owner_gpg_keyid = owner_gpg_keyid
        self.owner_gpg_use_default = owner_gpg_use_default
        self.owner_gpg_home = owner_gpg_home

    def set_func_key(self, func_gpg_keyid,
                     func_gpg_use_default, func_gpg_home):
        self.func_gpg_keyid = func_gpg_keyid
        self.func_gpg_use_default = func_gpg_use_default
        self.func_gpg_home = func_gpg_home

    def set_option(self, base_path, compact_json,
                   record_environment, use_dsse, timeout):
        self.base_path = base_path
        self.compact_json = compact_json
        self.record_environment = record_environment
        self.use_dsse = use_dsse
        self.timeout = timeout

    def execute_step(self):
        # 2024.10.4 nosho ディレクトリ移動は最上位の関数へ移動
        # Stepを実行するディレクトリへ移動（demo2/develop_repository/)
        # os.chdir("develop_repository")

        # Layout fileを取得(シーケンス図2.1)
        # 2024.10.10 nosho 検証メッセージ追加
        print("Layout fileを取得")
        metadata = Metadata.load(self.layoutfile_path)

        # Layout fileの検証(シーケンス図2.2)
        # Layout fileの署名検証に必要な公開鍵を取得
        # 6.21 nosho Layout file検証の関数を使わないように変更
        # 2024.11.06 in-totov3.0.0に合わせて変更
        layout_key_dict = {}
        # layout_key_dict.update(
        signer = load_public_key_from_file(
            # [self.owner_pubkey_path]   # 鍵のfile pathはlist型 →str型
            self.owner_pubkey_path
          )
        # )
        layout_key_dict[signer["keyid"]] = signer

        # Layout fileの検証(署名, 有効期限)
        # 2024.10.10 nosho 検証メッセージ追加
        print("Layout fileの署名検証中")
        verifylib.verify_metadata_signatures(metadata, layout_key_dict)
        # 2024.10.10 nosho 検証メッセージ追加
        print("Layout fileの署名検証OK")
        print("Layout fileの有効期限検証中")
        layout = metadata.get_payload()
        verifylib.verify_layout_expiration(layout)
        # 2024.10.10 nosho 検証メッセージ追加
        print("Layout fileの有効期限検証OK")

        # 7.4 nosho　Stepの取得(シーケンス図2.3)
        # 10.4 nosho Inspectも取得できるように分岐を追記
        if not self.inspect:
            # 2024.10.10 nosho 検証メッセージ追加
            msg = self.step_name + " Step"
            print(msg, "情報を取得")
            name_list = list(step.name for step in layout.steps)
            index = name_list.index(self.step_name)
            step_data = layout.steps[index]
        else:
            # 2024.10.10 nosho 検証メッセージ追加
            msg = self.step_name + " Inspection"
            print(msg, "情報を取得")
            name_list = list(inspec.name for inspec in layout.inspect)
            index = name_list.index(self.step_name)
            step_data = layout.inspect[index]

        # Stepの処理(シーケンス図2.4)
        # 7.4 nosho 追記 仮のLink metadataを取得するためにitem_listを取得
        # 2024.10.10 nosho 検証メッセージ追加
        print(msg, "のmaterials情報を取得")
        materials_rule_list = step_verify.get_rule_list(step_data, "materials")
        materials_item_list = step_verify.get_item_list(materials_rule_list)

        # 7.30　Link metadata作成前に処理する
        # materials_item_list = step_verify.get_item_list(materials_rule_list)

        """
        7.26 仮Link metadataは作成しない
        # stepの仮Link metadata作成
        key = interface.import_privatekey_from_file(self.func_privkey_path)
        runlib.in_toto_record_start(
          step_name=self.step_name,
          material_list=item_list,
          signing_key=key,
          use_dsse=True,
        )

        # 7.4 nosho 追記 作成した仮Link metadataを取得
        keyid = str(step_data.pubkeys[0])
        unfinished_fn = UNFINISHED_FILENAME_FORMAT.format(
            step_name=step_data.name, keyid=keyid
        )
        un_dir_path: str = "./"
        unfinished_path = os.path.join(un_dir_path, unfinished_fn)
        try:
            unfinished_link = Metadata.load(unfinished_path)
        except IOError:
            # 6.12 nosho exit()追記、return文削除
            exit("仮のLink metadataが見つかりません")
        """
        # materials検証
        # 6.24 nosho
        # materials情報がない場合はmaterials検証を行わないようにする処理はverify_step_materials内に記載
        # 7.4 nosho 変更 追記した仮link metadataとrule_listを引数に持たせる
        # 7.11 nosho MATCHルールのStep名に紐づくLink metadataのデータを取得
        # データ取得とともにLink metadataの検証も行う
        # 2024.10.10 nosho 検証メッセージ追加
        print(msg, "のmaterials検証中")
        chain_link_dict = step_verify.verify_step_materials(
            # step_data,
            materials_rule_list,
            materials_item_list,
            # unfinished_link,
            layout,
            self.link_dir_path
        )
        # 2024.10.10 nosho 検証メッセージ追加
        print(msg, "のmaterials検証OK")

        # stepのrun command実行
        # 6.27 nosho 関数処理の変更に伴う追記
        # 7.2 nosho 不要
        # command_list = step_verify.get_step_data(
        #     self.step_name,
        #     layout,
        #     "command"
        # )
        # print("run commands", step_data.expected_command)
        # 7.2 nosho in-totoライブラリの関数を利用するよう変更
        # step_verify.run_command(command_list)
        # record_streams =False
        """
        7.30 in_toto_runでコマンド実行するため不要
        runlib.execute_link(
            step_data.expected_command,
            record_streams=False,
            timeout=3,
            )
        """

        # stepのLink metadata生成＋署名
        # 6.27 nosho 関数処理の変更に伴う追記
        # 7.2 nosho 処理変更に伴う追記
        # products_list = step_verify.get_step_data(step_data, "products")
        # 7.9 nosho 追記 Link metadataを作成するためにitem_listを取得
        # 7.30 nosho in_toto_runの引数を準備
        # 2024.10.4 nosho 条件追記 inspect検証の場合にLinkは作成しないため
        if not self.inspect:
            products_rule_list = step_verify.get_rule_list(
                step_data, "products")
            products_item_list = step_verify.get_item_list(products_rule_list)

            # 2024.11.06 in-totov3.0.0に合わせて変更
            password = None
            # signer = interface.import_privatekey_from_file(
            signer = load_crypto_signer_from_pkcs8_file(
                self.func_privkey_path, password)

            # 2024.10.10 nosho 検証メッセージ追加
            print(msg, "のコマンド実行とLink metadataを生成中")
            runlib.in_toto_run(
                name=self.step_name,
                material_list=materials_item_list,
                product_list=products_item_list,
                link_cmd_args=step_data.expected_command,
                signer=signer,
                use_dsse=True,  # 9/30追記
                metadata_directory=self.link_dir_path
            )
            # 2024.10.10 nosho 検証メッセージ追加
            print(msg, "のコマンド実行とLink metadataの生成OK")

            """7.26 in-toto-recordからin-toto-runへ
            runlib.in_toto_record_stop(
            step_name=self.step_name,
            product_list=products_item_list,
            signing_key=key,
            metadata_directory=self.link_dir_path,
            command=step_data.expected_command,
            )
            """

            # 7.9 nosho 作成したLink metadataを検証のためにロード
            keyid = str(step_data.pubkeys[0])
            filename = FILENAME_FORMAT.format(
                step_name=step_data.name, keyid=keyid
            )
            # print("filename", filename)
            finished_path = os.path.join(self.link_dir_path, filename)

            try:
                finished_link = Metadata.load(finished_path)
            except IOError as e:
                exit("指定したLink metadataが存在しません", e)

            # 7.30 nosho finised_linkをchain_link_dictに追加
            link = finished_link.get_payload()
            chain_link_dict[step_data.name] = link
            # print("chain_link_dict", chain_link_dict)

            # productsの検証
            # 7.11 nosho MATCHルールのStep名に紐づくLink metadataのデータを取得
            # データ取得とともにLink metadataの検証も行う
            # 7.30 アーティファクトルール検証を最後に実施
            # 2024.10.10 nosho 検証メッセージ追加
            print(msg, "のproducts検証中")

            verifylib.verify_item_rules(
                step_data.name,
                "materials",
                step_data.expected_materials,
                chain_link_dict
            )

            verifylib.verify_item_rules(
                step_data.name,
                "products",
                step_data.expected_products,
                chain_link_dict
            )
            # 2024.10.10 nosho 検証メッセージ追加
            print(msg, "のproducts検証OK")
            print(msg, "Step 完了")

        else:
            print("Inspection 完了")
        """
        step_verify.verify_step_products(
            step_data,
            rule_list,
            finished_link,
            layout,
            self.link_dir_path
        )
        """
        # 2024.10.4 nosho ディレクトリ移動は最上位の関数へ移動
        # os.chdir("..")  # 最後にdemo2ディレクトリへ戻る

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
        # "../develop_repository/layout_file/root.layout")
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
