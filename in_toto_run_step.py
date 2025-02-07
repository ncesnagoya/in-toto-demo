"""
2025.02.04 nosho
in-toto-run-step.py

materials検証〜Link metadata作成までの処理を実行する
"""
import glob
import io
import logging
import os
import subprocess  # nosec
import sys
import tempfile
import time
from collections import defaultdict

import securesystemslib._gpg
import securesystemslib.exceptions
import securesystemslib.formats
import securesystemslib.hash
from securesystemslib.signer import Signer

import in_toto.exceptions
import in_toto.settings
from in_toto.formats import _check_hex, _check_str, _check_str_list
from in_toto.models._signer import GPGSigner
from in_toto.models.link import (
    FILENAME_FORMAT,
    FILENAME_FORMAT_SHORT,
    UNFINISHED_FILENAME_FORMAT,
    UNFINISHED_FILENAME_FORMAT_GLOB,
)
from in_toto.models.metadata import Envelope, Metablock, Metadata
from in_toto.resolver import (
    RESOLVER_FOR_URI_SCHEME,
    DirectoryResolver,
    FileResolver,
    OSTreeResolver,
    Resolver,
)
from in_toto import verifylib, runlib
import step_verify


def in_toto_run_step(
    step_name,
    layout,
    record_streams=True,
    gpg_keyid=None,
    gpg_use_default=False,
    gpg_home=None,
    exclude_patterns=None,
    base_path=None,
    compact_json=False,
    record_environment=False,
    normalize_line_endings=False,
    lstrip_paths=None,
    metadata_directory=None,
    use_dsse=True,
    timeout=in_toto.settings.LINK_CMD_EXEC_TIMEOUT,
    privkey_path=None,    # signer（元）からpathへ    
    inspect=False,
):

    """
    runlib.py > in-toto-run()をベースに、
    materials検証とproducts検証を追加し、Stepの処理を実行する

    <Arguments>


    <Exceptions>


    <Side Effects>

    <Returns>

    """

    # ↓順番変更
    # if signer:  # 鍵ロード前？
    #     runlib._check_signer(signer)

    # if gpg_keyid:    # 鍵ロード前？
    #     _check_hex(gpg_keyid)

    if exclude_patterns:
        _check_str_list(exclude_patterns)

    if base_path:
        _check_str(base_path)

    if metadata_directory:
        _check_str(metadata_directory)

    # ↓削除(引数にmaterials_listなし)
    # if material_list:
    #     LOG.info("Recording materials '%s'...", ", ".join(material_list))

    # ↓materials検証内で実行する
    # materials_dict = record_artifacts_as_dict(
    #     material_list,
    #     exclude_patterns=exclude_patterns,
    #     base_path=base_path,
    #     follow_symlink_dirs=True,
    #     normalize_line_endings=normalize_line_endings,
    #     lstrip_paths=lstrip_paths,
    # )

    # ↓追加：対象のStep/Inspection情報を取得
    if not inspect:
        # Layout file/Step実行の場合、functionaryの秘密鍵が必須。
        # 一方、Layout file/Inspection実行の場合、Link metadataへの署名は必須ではない
        if sum([bool(func_gpg_keyid),
                bool(func_privkey_path)]) != 1:
            exit(
                "Specify either'--signing-key <path>' or '--gpg [<keyid>]'"
            )

        if func_privkey_path:
            password = None
            signer = load_crypto_signer_from_pkcs8_file(
                func_privkey_path, password
            )
        elif:
            

        # ★Test★　指定したStepがLayout fileにない場合の挙動確認
        name_list = list(step.name for step in layout.steps)
        index = name_list.index(step_name)
        layout_step = layout.steps[index]

        # command情報を取得
        command = layout_step.expected_command
    else:
        name_list = list(step.name for step in layout.inspect)
        index = name_list.index(step_name)
        layout_step = layout.inspect[index]

        # command情報を取得
        command = layout_step.run

    # ↓追加：materials検証
    print("materialsを検証する")
    layout_step, materials_dict = verify_step_materials(
        # step_name,
        layout,
        # inspect,
        layout_step,    # step_name, inspectの代わりにStep情報渡す
        func_privkey_path,
        func_gpg_keyid,
        # func_gpg_home=func_gpg_home,
        base_path,
        link_dir_path
        )

    if command:
        runlib._check_str_list(command)
        # LOG.info("Running command '%s'...", " ".join(link_cmd_args))
        record_streams = True
        byproducts = runlib.execute_link(command, record_streams, timeout)
    else:
        byproducts = {}

    # ↓追加：command実行結果
    if byproducts["stderr"]:
        raise BadReturnValueError("")
    print("正常にcommandが実行されました")

    # ↓削除：products検証内で実施
    # if product_list:
    #     _check_str_list(product_list)
    #     LOG.info("Recording products '%s'...", ", ".join(product_list))

    # products_dict = record_artifacts_as_dict(
    #     product_list,
    #     exclude_patterns=exclude_patterns,
    #     base_path=base_path,
    #     follow_symlink_dirs=True,
    #     normalize_line_endings=normalize_line_endings,
    #     lstrip_paths=lstrip_paths,
    # )

    # ↓追加：products検証
    print("productsを検証する")
    products_dict = verify_step_products(
        layout_step,
        materials_dict,
        base_path,
        )

    # LOG.info("Creating link metadata...")
    environment = {}
    if record_environment:
        environment["workdir"] = os.getcwd().replace("\\", "/")

    link = in_toto.models.link.Link(
        name=step_name,
        materials=materials_dict,
        products=products_dict,
        command=command,
        byproducts=byproducts,
        environment=environment,
    )

    if use_dsse:
        # LOG.info("Generating link metadata using DSSE...")
        link_metadata = Envelope.from_signable(link)
    else:
        # LOG.info("Generating link metadata using Metablock...")
        link_metadata = Metablock(signed=link, compact_json=compact_json)

# ここまで　上の鍵判定の処理未記入
    if signer:
        LOG.info("Signing link metadata using passed signer...")
        runlib._check_signer(signer)
        print("Link metadataに署名する鍵を取得完了")

    elif gpg_keyid:
        LOG.info("Signing link metadata using passed GPG keyid...")
        signer = GPGSigner(keyid=gpg_keyid, homedir=gpg_home)

    elif gpg_use_default:
        LOG.info("Signing link metadata using default GPG key ...")
        signer = GPGSigner(keyid=None, homedir=gpg_home)

    # We need the signature's keyid to write the link to keyid infix'ed filename
    if signer:
        signature = link_metadata.create_signature(signer)
        signing_keyid = signature.keyid

        filename = FILENAME_FORMAT.format(step_name=name, keyid=signing_keyid)

        if metadata_directory is not None:
            filename = os.path.join(metadata_directory, filename)

        LOG.info("Storing link metadata to '%s'...", filename)
        link_metadata.dump(filename)


    return link_metadata



"""
in_toto_run_step2.py
2025.01.30 Functionaryクラスをなくす

Stepを実行するためのクラス
（実行時のカレントディレクトリ: demo2/）
"""
from in_toto.models.metadata import Metadata, Envelope, Metablock
# 2024.11.06 in-totov3.0.0に合わせて変更
# from securesystemslib import interface
from in_toto.models._signer import (
    GPGSigner,
    load_public_key_from_file,
    load_crypto_signer_from_pkcs8_file
    )
from securesystemslib._gpg import functions as gpg_interface
from in_toto import verifylib, runlib
import in_toto   # 2025.01.29 nosho メンバー追加に伴う
import step_verify
from securesystemslib.exceptions import (
    FormatError,
    # Error,
)
from in_toto.exceptions import (
    BadReturnValueError,
    # RuleVerificationError
)
import os
# import shlex
# import subprocess
# from shutil import copyfile
from in_toto.models.link import FILENAME_FORMAT
# import in_toto_run_step

# 2024.6.26 nosho クラス変数定義 基本的には# demo2/develop_repositoryからのpath
step_name = ""  # demo2からのpath
layoutfile_path = "../owner_ecu01/root.layout"
link_dir_path = "."
func_privkey_path = None
owner_pubkey_path = None
# 2024.10.04 nosho inspect検証でも使えるように追記
inspect = False
# 2025.01.29 nosho メンバー追加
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


# 2024.01.29 リファクタリング追加
def in_toto_run_step(
    step_name,
    layoutfile_path,
    link_dir_path=link_dir_path,
    inspect=inspect,
    owner_pubkey_path=owner_pubkey_path,
    owner_gpg_keyid=owner_gpg_keyid,
    # owner_gpg_use_default = False,
    owner_gpg_home=owner_gpg_home,
    func_privkey_path=func_privkey_path,
    func_gpg_keyid=func_gpg_keyid,
    # func_gpg_use_default=False,
    func_gpg_home=func_gpg_home,
    base_path=base_path,
    compact_json=compact_json,
    record_environment=record_environment,
    use_dsse=use_dsse,
    timeout=timeout
):
    """
    Stepを実行する
    """
    msg = step_name + " Step"
    print(msg, "を実行")

    # Layout file検証
    print("Laytout fileを検証する")
    layout = verify_layout(
        layoutfile_path,
        owner_pubkey_path,
        owner_gpg_keyid,
        owner_gpg_home,
        )

    # # 確認用2025.01.30 nosho layout file検証のチェック
    # print("layout file検証が正常に実行できました")
    # return 0

    # materials検証
    print("materialsを検証する")
    layout_step, materials_dict = verify_step_materials(
        step_name,
        layout,
        inspect,
        func_privkey_path,
        func_gpg_keyid,
        # func_gpg_home=func_gpg_home,
        base_path,
        link_dir_path
        )

    print("materials_dict: ", materials_dict)

    # # 確認用2025.01.30 nosho materials検証のチェック
    # print("materials検証が正常に実行できました")
    # return 0

    # command実行
    # 対象のStep情報からcommandの情報を取得する
    print("commandを実行する")
    command, byproducts = command_exe(
        layout_step,
        timeout,
        inspect
        )

    # # 確認用2025.01.30 nosho command実行のチェック
    # print("command実行が正常に実行できました")
    # return 0

    # products検証
    print("productsを検証する")
    products_dict = verify_step_products(
        layout_step,
        materials_dict,
        base_path,
        )

    # # 確認用2025.02.03 nosho products検証のチェック
    # print("products検証が正常に実行できました")
    # return 0

    # Link metadata作成
    print("Link metadataを作成する")
    create_link(
        step_name,
        materials_dict,
        command,
        products_dict,
        func_privkey_path,
        func_gpg_keyid,
        func_gpg_home,
        byproducts,
        compact_json,
        record_environment,
        use_dsse,
        link_dir_path,
        )

    # 確認用2025.02.03 nosho Link metadata作成のチェック
    print("Link metadata作成が正常に実行できました")
    return 0


def verify_layout(
        layoutfile_path,
        owner_pubkey_path=None,
        owner_gpg_keyid=None,
        owner_gpg_home=None,
        ):
    """
    Layout fileを検証する

    return:
        Layout file(layout型)

    exception:
        SignatureVerificationError
        TimeExpirationError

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

    # Layout fileの署名検証
    print("Layout fileの署名を検証中")
    verifylib.verify_metadata_signatures(metadata, layout_key_dict)
    print("Layout fileの署名検証OK")

    # Layout fileの有効期限検証
    print("Layout fileの有効期限を検証中")
    layout = metadata.get_payload()
    verifylib.verify_layout_expiration(layout)
    print("Layout fileの有効期限検証OK")

    return layout


def verify_step_materials(
        step_name,
        layout,
        inspect=False,
        func_privkey_path=None,
        func_gpg_keyid=None,
        # func_gpg_home=None,
        base_path=None,
        link_dir_path=".",
):

    """
    materials検証を実行する

    """

    # layout fileからStep/Inspectionの情報を取得する
    msg = step_name + " Step"
    print(msg, "情報をLayout fileから取得")

    if not inspect:
        # Layout file/Step実行の場合、functionaryの秘密鍵が必須。
        # 一方、Layout file/Inspection実行の場合、Link metadataへの署名は必須ではない
        if sum([bool(func_gpg_keyid),
                bool(func_privkey_path)]) != 1:
            exit(
                "Specify either'--signing-key <path>' or '--gpg [<keyid>]'"
            )

        # ★Test★　指定したStepがLayout fileにない場合の挙動確認
        name_list = list(step.name for step in layout.steps)
        index = name_list.index(step_name)
        layout_step = layout.steps[index]

    else:
        name_list = list(step.name for step in layout.inspect)
        index = name_list.index(step_name)
        layout_step = layout.inspect[index]

    # Option引数のデータ型チェック
    if base_path:
        runlib._check_str(base_path)

    if link_dir_path:
        runlib._check_str(link_dir_path)

    # materials情報を取得（検証で扱いやすい形に変換、辞書型のリストを作成）
    materials_rule_list = step_verify.get_rule_list(layout_step, "materials")
    materials_item_list = set(step_verify.get_item_list(materials_rule_list))

    materials_dict = {}

    for rule in materials_rule_list:
        _type = rule["rule_type"]
        pattern = rule["pattern"]
        consumed = set()
        chain_link_dict = {}

        if _type == "match":
            # matchルールで指定されたStepのLink metadataを取得
            # ★Test★　指定したStepがLayout fileにない場合の挙動確認
            match_step_name = rule["dest_name"]
            name_list = list(step.name for step in layout.steps)
            index = name_list.index(match_step_name)
            match_step_data = layout.steps[index]

            # matchルールで指定されたStepの公開鍵を取得
            authorized_keyid = str(match_step_data.pubkeys[0])
            authorized_key = layout.keys.get(authorized_keyid)

            # load_match_link(): Link metadataのロードと検証を実行する関数
            match_link_dict = step_verify.verify_chain_link(
                match_step_data,
                authorized_key,
                link_dir_path
                )

            # Step名に紐づくLink metadataデータ（辞書）
            chain_link_dict[match_step_name] = match_link_dict

            # MATCHで指定されたファイルのハッシュ計算
            artifacts_list = []
            artifacts_list.append(pattern)
            artifacts_dict = runlib.record_artifacts_as_dict(
                artifacts_list,
                base_path=base_path,
            )
            materials_dict.update(artifacts_dict)

            # 計算したハッシュとLink metadataのハッシュを比較
            consumed = step_verify.verify_match_rule_re(
                rule,
                artifacts_dict,
                match_link_dict,
            )

        elif _type == "disallow":
            verifylib.verify_disallow_rule(pattern, materials_item_list)

        elif _type in ("create", "delete", "modify", "allow", "require"):
            print("Warning⚠ 検証スキップ materials検証の指定ルールではない")

        else:
            raise FormatError(
                "Invaldid rule type '{}'.".format(_type)
            )

        materials_item_list -= consumed
    print("step_verify.materials検証OK")

    return layout_step, materials_dict


def command_exe(
        layout_step,
        timeout=in_toto.settings.LINK_CMD_EXEC_TIMEOUT,
        inspect=False
        ):

    """
    commandを実行する
    """
    # ★Test★　commandがない場合どうなるかチェック必要

    if not inspect:
        command = layout_step.expected_command
    else:
        command = layout_step.run

    runlib._check_str_list(command)
    record_streams = True
    byproducts = runlib.execute_link(command, record_streams, timeout)

    if byproducts["stderr"]:
        raise BadReturnValueError("")
    print("正常にcommandが実行されました")

    return command, byproducts


def verify_step_products(
        layout_step,
        materials_dict,
        base_path=None,
        ):

    """
    products検証を実行する
    """

    # products情報を取得（検証で扱いやすい形に変換、辞書型のリストを作成）
    products_rule_list = step_verify.get_rule_list(layout_step, "products")

    # products_item_list：(Linkに書き込むデータlist = disallow, delete除く)
    # deleteを指定した場合の挙動のテスト必要
    products_item_list = set(step_verify.get_item_list(products_rule_list))

    # ファイルのハッシュ計算（一括で行う)
    # 一括でハッシュ化する際はdeleteルールで指定したファイルは除く必要あり
    products_dict = runlib.record_artifacts_as_dict(
        products_item_list,
        base_path=base_path,
    )

    materials_paths = set(materials_dict.keys())
    products_paths = set(products_dict.keys())

    # products_dict = {}

    for rule in products_rule_list:
        _type = rule["rule_type"]
        pattern = rule["pattern"]
        consumed = set()
        # chain_link_dict = {}

        if _type == "match":
            print("Warning⚠ 検証スキップ products検証の指定ルールではない")

        elif _type == "create":
            consumed = verifylib.verify_create_rule(
                pattern, products_item_list, materials_paths, products_paths
            )

        elif _type == "delete":
            consumed = verifylib.verify_delete_rule(
                pattern, products_item_list, materials_paths, products_paths
            )

        elif _type == "modify":
            consumed = verifylib.verify_modify_rule(
                pattern, products_item_list, materials_dict, products_dict
            )

        elif _type == "allow":
            consumed = verifylib.verify_allow_rule(pattern, products_item_list)

        elif _type == "disallow":
            verifylib.verify_disallow_rule(pattern, products_item_list)

        elif _type == "require":
            verifylib.verify_require_rule(pattern, products_item_list)

        else:
            raise FormatError(
                "Invaldid rule type '{}'.".format(_type)
            )

        products_item_list -= consumed
    print("step_verify.materials検証OK")

    return products_dict


def create_link(
        step_name,
        materials_dict,
        command,
        products_dict,
        record_environment=record_environment,
        func_privkey_path=None,
        func_gpg_keyid=None,
        func_gpg_home=None,
        byproducts=None,
        compact_json=False,
        use_dsse=True,
        link_dir_path=".",
        ):
    """
    Link metadataを作成する
    """
    environment = {}
    if record_environment:
        environment["workdir"] = os.getcwd().replace("\\", "/")

    print("Link metadataに記録するデータを生成中")
    link = in_toto.models.link.Link(
        name=step_name,
        materials=materials_dict,
        products=products_dict,
        byproducts=byproducts,
        command=command,
        environment=environment,
    )

    if use_dsse:
        # LOG.info("Generating link metadata using DSSE...")
        link_metadata = Envelope.from_signable(link)
    else:
        # LOG.info("Generating link metadata using Metablock...")
        link_metadata = Metablock(
            signed=link,
            compact_json=compact_json
        )

    print("Link metadataに署名する鍵を取得中")
    # もし `--gpg` が引数なしで設定されていた場合は `True` となり、
    # デフォルトの鍵で署名しようとします。
    gpg_use_default = func_gpg_keyid is True
    if func_gpg_keyid is not True:
        gpg_keyid = func_gpg_keyid

    if func_privkey_path:
        password = None
        signer = load_crypto_signer_from_pkcs8_file(
            func_privkey_path, password
        )
        runlib._check_signer(signer)
        print("Link metadataに署名する鍵を取得完了")

    elif func_gpg_keyid:
        runlib._check_hex(gpg_keyid)
        signer = GPGSigner(keyid=gpg_keyid, homedir=func_gpg_home)
        print("Link metadataに署名する鍵を取得完了")

    elif gpg_use_default:
        signer = GPGSigner(keyid=None, homedir=func_gpg_home)
        print("Link metadataに署名する鍵を取得完了")

    if signer:
        print("Link metadataに署名中")
        signature = link_metadata.create_signature(signer)
        signing_keyid = signature.keyid

        filename = FILENAME_FORMAT.format(
            step_name=step_name, keyid=signing_keyid)

        if link_dir_path is not None:
            filename = os.path.join(link_dir_path, filename)

        # LOG.info("Storing link metadata to '%s'...", filename)
        print("Storing link metadata to ...", filename)
        link_metadata.dump(filename)
        print("Link metadata生成完了")

    return link_metadata
