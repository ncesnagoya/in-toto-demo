"""
functionary.py
2025.04.16 nosho

StepとInspectionを実行する

"""
import os
import sys
import argparse
import step_verify
import in_toto.settings

from in_toto.models.metadata import Metadata, Envelope, Metablock
from in_toto.models._signer import (
    load_public_key_from_file,
    load_crypto_signer_from_pkcs8_file
)
from in_toto import verifylib
from in_toto.runlib import (
    _check_signer,
    record_artifacts_as_dict,
    execute_link,
)
from getpass import getpass
from in_toto.models.link import FILENAME_FORMAT
from securesystemslib._gpg import functions as gpg_interface
from in_toto.exceptions import (
    BadReturnValueError,
    RuleVerificationError,
    SignatureVerificationError,
    LayoutExpiredError,
)
from securesystemslib.exceptions import FormatError
from in_toto.formats import _check_hex, _check_str, _check_str_list
from in_toto.models._signer import GPGSigner
import param_msg
import intoto_banners as banner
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
    RUN_TIMEOUT_ARGS,
    RUN_TIMEOUT_KWARGS,
    SIGNING_KEY_ARGS,
    SIGNING_KEY_KWARGS,
    parse_password_and_prompt_args,
    sort_action_groups,
    title_case_action_groups,
)


def execute_step(
    step_name,
    layout_path,
    layout_gpg_keyid=None,
    layout_gpg_home=None,
    verification_keys=None,
    link_dir_path=".",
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
    use_dsse=False,
    timeout=in_toto.settings.LINK_CMD_EXEC_TIMEOUT,
    signer=None,
    inspect=False,
):
    """
    Stepを実行する

    Arguments:
        step_name:
            検証対象のStep名 or Inspectionのユニークな名前
        layout path:
            layout fileのパス
        layout_gpg_keyid=None (optional):
            Layout fileの署名検証に使用されるローカルの gpg 鍵を識別するための keyid
        layout_gpg_home=None (optional):
            gpg のホームディレクトリへのパス
        verification_keys (optional):
            Layout fileの署名検証をするための securesystemslib用の鍵
        link_dir_path (optional):
            取得するメタデータの格納先パス（default: カレントディレクトリ）
        record_streams=False (optional):
            リンクコマンドの標準出力と標準エラーを、コマンドの実行中に表示するだけでなく、
            リンクメタデータに記録するかどうかを示す
        gpg_keyid (optional):
            結果のリンクメタデータに署名するためのローカル gpg 鍵を識別するための keyid.
        gpg_use_default (optional):
            果のリンクメタデータへの署名にデフォルトの gpg 鍵を使うかどうかを示す
        gpg_home=None (optional)
            gpg のホームディレクトリへのパス
        exclude_patterns=None (optional)
            アーティファクトとして記録される特定のファイルを除外するためのファイル名パターン
            のリスト ["*.link*", ".git", "*.pyc", "*~"]
        base_path=None (optional)
            アーティファクトを記録する相対パス
        compact_json=False (optional)
            結果のリンクメタデータを メタデータを最もコンパクトな JSON 表現で記述するかどうか
            を示す
        record_environment=False (optional)
            結果のリンクメタデータに環境に関する情報を追加するかどうかを示す
        normalize_line_endings=False (optional)
            クロスプラットフォーム対応のために、ハッシュ化する前にアーティファクトの行末を正規
            化するかどうかを示す
        lstrip_paths=None (optional)
            結果のリンクメタデータに格納する前に、アーティファクトのパスの左側を削除するために
            使用するパスのリスト
        metadata_directory=None (optional)
            結果のリンクメタデータ・ファイルを書き込むディレクトリ・パス
            （default: カレントディレクトリ）
        use_dsse=False (optional)
            メタデータの生成に DSSE を使用するかどうかを示すboolean
        timeout
            コマンドの最大タイムアウトを秒単位で示す整数
        signer (optional):
            結果のリンクメタデータに署名するためのデータ
        inspect
            Step or Inspectionのどちらを実行するかのbool値

    Raises:
        securesystemslib.exceptions.FormatError:
            不正な引数
        subprocess.TimeoutExpired
            コマンドがタイムアウトしたエラー
        IOError, FileNotFoundError, NotADirectoryError, PermissionError:
            Link metadataが書き込めないエラ
        securesystemslib.exceptions.CryptoError, \
            securesystemslib.exceptions.UnsupportedAlgorithmError:
            署名エラー
        ValueError, OSError, securesystemslib._gpg.exceptions.CommandError, \
            securesystemslib._gpg.exceptions.KeyNotFoundError:
            gpg署名エラー

    """
    # Layout file検証
    print(param_msg.LAYOUT_START)

    layout = _verify_layout(
        layout_path,
        verification_keys,
        layout_gpg_keyid,
        layout_gpg_home,
    )

    # formatsのチェック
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

    # materials検証
    print(param_msg.VERIFY_MATERIALS_START)
    layout_step, materials_dict = _verify_step_materials(
        step_name,
        layout,
        inspect,
        link_dir_path,
        exclude_patterns,
        base_path,
        normalize_line_endings,
        lstrip_paths,
    )

    # command実行
    print(param_msg.COMMAND_START)

    if not inspect:
        # Stepのcommand情報取得
        link_cmd_args = layout_step.expected_command
    else:
        # Inspectionのcommand情報取得
        link_cmd_args = layout_step.run

    byproducts = _exeute_cmd(
        link_cmd_args,
        record_streams,
        timeout,
    )

    # products検証
    print(param_msg.VERIFY_PRODUCTS_START)
    products_dict = _verify_step_products(
        layout_step,
        materials_dict,
        exclude_patterns,
        base_path,
        normalize_line_endings,
        lstrip_paths,
    )

    # Link metadata作成
    print(param_msg.CREATE_LINK_START)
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
        layout path:
            layout fileのパス
        layout_gpg_keyid=None (Option):
            Layout fileの署名検証に使用されるローカルの gpg 鍵を識別するための keyid
        layout_gpg_home=None (Option):
            gpg のホームディレクトリへのパス
    Raises:
        SignatureVerificationError:
            署名検証エラー
        TimeExpirationError:
            有効期限エラー
    Returns:
        Layout file

    """
    # Layout fileのロード
    metadata = Metadata.load(layout_path)

    # Layout fileの公開鍵をロード
    layout_key_dict = {}

    #  gpg鍵用の処理
    if gpg_keyid is not None:
        layout_key_dict.update(
            gpg_interface.export_pubkeys(gpg_keyid, homedir=gpg_home)
        )

    # gpg以外の鍵用の処理
    if verification_keys:
        for path in verification_keys:
            key = load_public_key_from_file(path)
            layout_key_dict[key["keyid"]] = key

    try:
        # Layout fileの署名検証
        verifylib.verify_metadata_signatures(metadata, layout_key_dict)

        # Layout fileの有効期限検証
        layout = metadata.get_payload()
        verifylib.verify_layout_expiration(layout)

    except SignatureVerificationError:
        # print(param_msg.ER_LAYOUT_SIG)
        # 2025.09.24 nosho print_baner時のエラー例外処理追加
        try:
            banner.print_banner(
                banner.BANNER_DEFENDED,
                color=banner.WHITE+banner.DARK_BLUE_BG,
                text=param_msg.ER_LAYOUT_SIG)
        except Exception as e:
            print(f"verify_layout banner failed: {e}")
        sys.exit(1)
    except LayoutExpiredError:
        # print(param_msg.ER_LAYOUT_DATE)
        # 2025.09.24 nosho print_baner時のエラー例外処理追加
        try:
            banner.print_banner(
                banner.BANNER_DEFENDED,
                color=banner.WHITE+banner.DARK_BLUE_BG,
                text=param_msg.ER_LAYOUT_DATE)
        except Exception as e:
            print(f"verify_layout banner failed: {e}")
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
):
    """
    materials検証を実行する

    Arguments:
        step_name:
            実行するStepの名前
        layout:
            Layout file
        inspect:
            Inspectionを実行する
        exclude_patterns=None (Option):
            アーティファクトとして記録される特定のファイルを除外するためのファイル名パターン
            のリスト ["*.link*", ".git", "*.pyc", "*~"]
        base_path=None (Option):
            アーティファクトを記録する相対パス
        normalize_line_endings=False (Option):
            クロスプラットフォーム対応のために、ハッシュ化する前にアーティファクトの行末を正規
            化するかどうかを示す
        lstrip_paths=None (Option):
            結果のリンクメタデータに格納する前に、アーティファクトのパスの左側を削除するために
            使用するパスのリスト
        link_dir_path:
            取得するメタデータの格納先パス

    Raises:
        RuleVerificationError:
            アーティファクトルール検証エラー
        FormatError:
            不正な引数のエラー
    Returns:
        materials_dict:
            検証済みmaterials情報（ファイル名とハッシュの辞書）


    """
    try:
        if not inspect:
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

    # Stepの処理
    # materials情報を取得
    materials_rule_list = step_verify.get_rule_list(layout_step, "materials")

    materials_dict = {}
    artifacts_list = []
    artifact_queue = set()

    chain_link_dict = {}

    verifylib.RULE_TRACE.clear()
    verifylib.RULE_TRACE["source_name"] = layout_step.name
    verifylib.RULE_TRACE["source_type"] = "materials"
    verifylib.RULE_TRACE["materials"] = list(materials_dict)
    verifylib.RULE_TRACE["products"] = []
    verifylib.RULE_TRACE["trace"] = []

    try:
        for rule in materials_rule_list:
            _type = rule["rule_type"]
            pattern = rule["pattern"]

            consumed = set()
            artifacts_list.clear()

            if _type == "match":
                # matchルールで指定されたStepのLink metadataを取得
                match_step_name = rule["dest_name"]
                try:
                    name_list = list(step.name for step in layout.steps)
                    index = name_list.index(match_step_name)
                    match_step_data = layout.steps[index]

                    # matchルールで指定されたStepの公開鍵を取得
                    authorized_keyid = str(match_step_data.pubkeys[0])
                    authorized_key = layout.keys.get(authorized_keyid)

                    match_link_dict = step_verify.verify_chain_link(
                        match_step_data,
                        # layout,
                        authorized_key,
                        link_dir_path
                        )

                    chain_link_dict[match_step_name] = match_link_dict
                except ValueError:
                    print(param_msg.WARN_4, match_step_name, param_msg.ER_NO)
                except FileNotFoundError:
                    pass

                artifacts_list.append(pattern)
                material_hash = record_artifacts_as_dict(
                    artifacts_list,
                    exclude_patterns=exclude_patterns,
                    base_path=base_path,
                    follow_symlink_dirs=True,
                    normalize_line_endings=normalize_line_endings,
                    lstrip_paths=lstrip_paths,
                )

                artifact_queue.update(set(material_hash.keys()))

                # 計算したハッシュとLink metadataのハッシュを比較
                if not material_hash.keys():
                    print(param_msg.WARN_1, _type,  pattern,
                          param_msg.NO_EXIST)
                    artifact_queue.update(set([pattern]))
                    continue

                consumed = step_verify.verify_match_rule_with_alerts(
                    rule, artifact_queue, material_hash, chain_link_dict,
                )
                materials_dict.update(material_hash)

            elif _type == "allow":
                artifacts_list.append(pattern)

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
                verifylib.verify_disallow_rule(pattern, artifact_queue)

            elif _type == "require":
                artifacts_list.append(pattern)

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

            elif _type in {"create", "delete", "modify"}:
                artifact_queue.update(set([pattern]))
                print(param_msg.WARN_2, _type, param_msg.FAIL_RULE)

            artifact_queue -= consumed

            verifylib.RULE_TRACE["trace"].append(
                {"rule": rule, "queue": list(artifact_queue)}
            )
    except RuleVerificationError:
        print(param_msg.ERROR, param_msg.ER_RULE)
        if _type == "require":
            print(param_msg.ER_MATERIALS, "[", _type, pattern,
                  param_msg.NO_EXIST)
        # 2025.09.24 nosho print_baner時のエラー例外処理追加
        try:
            banner.print_banner(
                banner.BANNER_DEFENDED,
                color=banner.WHITE+banner.DARK_BLUE_BG,
                text=param_msg.ERROR+param_msg.ER_RULE)
        except Exception as e:
            print(f"verify_materials banner failed: {e}")
        sys.exit(1)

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
        link_cmd_args:
            command情報
        record_environment=False (Option):
            結果のリンクメタデータに環境に関する情報を追加するかどうかを示す
        timeout:
            コマンドの最大タイムアウトを秒単位で示す整数

    Raises:
        subprocess.TimeoutExpired:
            コマンドのタイムアウトエラー
        BadReturnValueError:
            コマンド実行が失敗した場合のエラー

    Returns:
        byproducts
            実行結果の副産物（stdout,etderr,return-value）

    """
    if link_cmd_args:
        _check_str_list(link_cmd_args)
        byproducts = execute_link(link_cmd_args, record_streams, timeout)

        if byproducts["stderr"]:
            raise BadReturnValueError(param_msg.ER_EXCUTE_CMD)
    else:
        byproducts = {}

    print(param_msg.COMMAND_COMPLETED)

    return byproducts


def _verify_step_products(
        layout_step,
        materials_dict,
        exclude_patterns=None,
        base_path=None,
        normalize_line_endings=False,
        lstrip_paths=None,
):
    """
    products検証を実行する

    Arguments:
        layout_step:
            実行するStepのLayout file情報
        materials_dict:
            実行するStepのmaterials情報（ファイル名とハッシュの辞書）
        exclude_patterns=None (Option):
            アーティファクトとして記録される特定のファイルを除外するためのファイル名パターン
            のリスト ["*.link*", ".git", "*.pyc", "*~"]
        base_path=None (Option):
            アーティファクトを記録する相対パス
        normalize_line_endings=False (Option):
            クロスプラットフォーム対応のために、ハッシュ化する前にアーティファクトの行末を正規
            化するかどうかを示す
        lstrip_paths=None (Option):
            結果のリンクメタデータに格納する前に、アーティファクトのパスの左側を削除するために
            使用するパスのリスト

    Raises:
        RuleVerificationError:
            アーティファクトルール検証エラー
        FormatError:
            不正な引数のエラー

    Returns:
        products_dict:
            検証済みProducts情報

    """
    # products情報を取得
    products_rule_list = step_verify.get_rule_list(layout_step, "products")

    materials_paths = set(materials_dict.keys())
    products_paths = set()

    products_dict = {}
    artifacts_list = []
    artifact_queue = set()

    verifylib.RULE_TRACE.clear()
    verifylib.RULE_TRACE["source_name"] = layout_step.name
    verifylib.RULE_TRACE["source_type"] = "products"
    verifylib.RULE_TRACE["materials"] = list(materials_dict)
    verifylib.RULE_TRACE["products"] = list(products_dict)
    verifylib.RULE_TRACE["trace"] = []

    try:
        for rule in products_rule_list:
            _type = rule["rule_type"]
            pattern = rule["pattern"]

            consumed = set()

            artifacts_list.clear()

            if _type == "create":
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

                consumed = step_verify.verify_modify_rule_with_alerts(
                    pattern, artifact_queue, materials_dict, product_hash
                )

                products_dict.update(product_hash)

            elif _type == "allow":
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

                products_dict.update(product_hash)

            elif _type == "disallow":
                verifylib.verify_disallow_rule(pattern, artifact_queue)

            elif _type == "require":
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

                products_dict.update(product_hash)

            elif _type == "match":
                artifact_queue.update(set([pattern]))
                print(param_msg.WARN_3, _type, param_msg.FAIL_RULE)

            artifact_queue -= consumed

            verifylib.RULE_TRACE["trace"].append(
                {"rule": rule, "queue": list(artifact_queue)}
            )

    except RuleVerificationError:
        # print(param_msg.ERROR, param_msg.ER_RULE)
        if _type == "require":
            print(param_msg.ER_PRODUCTS, "[", _type, pattern,
                  param_msg.NO_EXIST)
            # 2025.09.24 nosho print_baner時のエラー例外処理追加
        try:
            banner.print_banner(
                banner.BANNER_DEFENDED,
                color=banner.WHITE+banner.DARK_BLUE_BG,
                text=param_msg.ERROR+param_msg.ER_RULE)
        except Exception as e:
            print(f"verify products banner failed: {e}")
        sys.exit(1)

    print(param_msg.VERIFY_PRODUCTS_COMPLETED)

    return products_dict


def _create_link(
        name,
        materials_dict,
        products_dict,
        link_cmd_args,
        gpg_keyid=None,
        gpg_use_default=False,
        gpg_home=None,
        compact_json=False,
        record_environment=False,
        metadata_directory=None,
        use_dsse=False,
        signer=None,
        byproducts={},
):
    """
    Link metadataを作成する

    Arguments:
        name:
            検証対象のStep名
        materials_dict:
            Link metadataに書き込むmaterials情報
        products_dict:
            Link metadataに書き込むproducts情報
        link_cmd_args:
            Link metadataに書き込むcommand情報
        gpg_keyid=None (Option):
            結果のリンクメタデータに署名するために使用されるローカルの gpg 鍵を識別するためのkeyid
        gpg_use_default=False (Option):
            結果のリンクメタデータへの署名にデフォルトの gpg 鍵を使うかどうかを示す
        gpg_home=None (Option):
            gpg のホームディレクトリへのパス
        compact_json=False (Option):
            結果のリンクメタデータを メタデータを最もコンパクトな JSON 表現で記述するかどうかを示す
        record_environment=False (Option):
            結果のリンクメタデータに環境に関する情報を追加するかどうかを示す
        metadata_directory=None (Option):
            結果のリンクメタデータ・ファイルを書き込むディレクトリ・パス
        use_dsse=False (Option):
            メタデータの生成に DSSE を使用するかどうかを示す
        signer=None:
            結果のリンクメタデータに署名するためのデータ
        byproducts:
            実行結果の副産物（stdout,etderr,return-value）

    Raises:
        IOError, FileNotFoundError, NotADirectoryError, PermissionError:
            Link metadataが書き込めないエラ
        securesystemslib.exceptions.CryptoError, \
            securesystemslib.exceptions.UnsupportedAlgorithmError:
            署名エラー
        ValueError, OSError, securesystemslib._gpg.exceptions.CommandError, \
            securesystemslib._gpg.exceptions.KeyNotFoundError:
            gpg署名エラー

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
        link_metadata = Envelope.from_signable(link)
    else:
        link_metadata = Metablock(signed=link, compact_json=compact_json)

    if signer:
        pass

    elif gpg_keyid:
        signer = GPGSigner(keyid=gpg_keyid, homedir=gpg_home)

    elif gpg_use_default:
        signer = GPGSigner(keyid=None, homedir=gpg_home)

    if signer:
        signature = link_metadata.create_signature(signer)
        signing_keyid = signature.keyid

        filename = FILENAME_FORMAT.format(step_name=name, keyid=signing_keyid)

        if metadata_directory is not None:
            filename = os.path.join(metadata_directory, filename)

        link_metadata.dump(filename)
        print(param_msg.CREATE_LINK_COMPLETED)

    return link_metadata


def create_parser():
    """
    functionary.pyをコマンドラインから実行するための引数を定義

    """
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


def main():
    parser = create_parser()
    args = parser.parse_args()

    if not (args.layout_gpg_keyid or args.verification_keys):
        print(param_msg.ER_LAYOUT_KEY)
        parser.print_usage()
        sys.exit(1)

    if not args.inspect:
        # msg文作成
        msg = "Step " + args.step_name

        # 署名鍵のチェックとロード(Stepでは署名鍵が必須のため)
        if sum([bool(args.gpg), bool(args.signing_key)]) != 1:
            print(param_msg.ER_LINK_KEY)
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
            gpg_keyid=gpg_keyid,
            gpg_use_default=gpg_use_default,
            gpg_home=args.gpg_home,
            signer=signer,
            exclude_patterns=args.exclude_patterns,
            base_path=args.base_path,
            lstrip_paths=args.lstrip_paths,
            metadata_directory=args.metadata_directory,
            use_dsse=args.use_dsse,
            timeout=args.run_timeout,
            inspect=args.inspect,
        )
    except Exception as e:
        print(param_msg.ERROR, e)
        parser.print_usage()
        sys.exit(1)

    print(param_msg.STEP_ICON, msg, param_msg.END)

    # 2025.08.21 nosho print_baner時のエラー例外処理追加
    if args.inspect:
        try:
        #   if file_object.read() == b'evil content':
        #     banner.print_banner(
        #         banner.BANNER_COMPROMISED,
        #         color=banner.HITE+banner.RED_BG,
        #         text='')

        #   else:
            banner.print_banner(
                banner.BANNER_DELIVERING,
                color=banner.WHITE+banner.GREEN_BG,
                text='')
        except Exception as e:
            print(f": {e}")

    sys.exit(0)


if __name__ == "__main__":
    main()
