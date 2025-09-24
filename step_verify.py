"""
functionary.py (Step実行) の中で利用する関数
"""

import sys
import os
import subprocess
import logging
import fnmatch

from in_toto.models.metadata import Metadata
import in_toto.settings
from securesystemslib.exceptions import Error

import in_toto.rulelib
from in_toto.runlib import record_artifacts_as_dict
import in_toto.models.link
from in_toto.exceptions import (
    SignatureVerificationError,
)
import param_msg
import intoto_banners as banner

LOG = logging.getLogger(__name__)
ORIGINAL_FUNCTION = record_artifacts_as_dict


def get_rule_list(step_data, itemname):
    """
    検証対象のStepのmaterials or productsのアーティファクトルールを
    検証で扱いやすい形に変換し、辞書型のリストを作成して返す

    <Arguments>
        step_data:検証対象のStep情報(dict)
        itemname: materials/productsどちらかの文字列
    return:
        rule_list: step_dataのitemnameに相当するルールのリスト

    <Exceptions>
        FormatError: Layout file上でartifactsルールの記述フォーマットの不正

    """
    if itemname == "materials":
        items = step_data.expected_materials
    elif itemname == "products":
        items = step_data.expected_products
    else:
        exit("意図しないitem名のためStep処理終了")

    rule_list = []
    for item in items:
        rule_data = in_toto.rulelib.unpack_rule(item)
        rule_list.append(rule_data)

    return rule_list


def get_item_list(rule_list):
    """
    rule_listからファイル情報を取り出しList化して返す

    <Arguments>
        rule_list: artifactsルールの情報を辞書型に変換して再度List化したデータ

    return:
        item_list: itemnameに相当するファイル名のリスト

    <Exceptions>
        FormatError: Layout file上でartifactsルールの記述フォーマットの不正

    """
    item_list = []
    for rule_data in rule_list:
        if rule_data["rule_type"] != "disallow":
            item_list.append(rule_data["pattern"])
        else:
            break

    return item_list


def load_match_link(step_data, authorized_key, link_dir_path):
    """
    7.10 追記
    MATCHルールに紐づくStepのLink metadataをロード、署名検証をして
    Link metadata情報の辞書型データを返す

    <Arguments>
        step_data: Link metadataを取得したいStep情報
        ✗layout: layout file(layout型)
        authorized_key: step_dataに紐づく公開鍵情報
        link_dir_path: Link metadataのディレクトリパス

    return:
        match_step_dict: itemnameに相当するlink metadataの辞書

    <Exceptions>
        SignatureVerificationError, FormatError

    """
    authorized_keyid = str(step_data.pubkeys[0])
    filename = in_toto.models.link.FILENAME_FORMAT.format(
        step_name=step_data.name, keyid=authorized_keyid
    )
    filepath = os.path.join(link_dir_path, filename)

    linkmetadata = Metadata.load(filepath)

    try:
        linkmetadata.verify_signature(authorized_key)

    except SignatureVerificationError:
        # print(param_msg.ERROR, step_data.name, param_msg.ER_LINK_SIG)
        # 2025.09.24 nosho print_baner時のエラー例外処理追加
        try:
            banner.print_banner(
                banner.BANNER_DEFENDED,
                color=banner.WHITE+banner.DARK_BLUE_BG,
                text=param_msg.ERROR+step_data.name+param_msg.ER_LINK_SIG)
        except Exception as e:
            print(f"step_verify load_match_link banner failed: {e}")
        sys.exit(1)

    match_link_dict = linkmetadata.get_payload()

    return match_link_dict


def get_chain_link_dict(rule_list, layout, link_dir_path):
    """
    Link metadataのロードとロードしたLink metadataの検証、
    実行するStepのmaterialsの正しさを検証する

    <Arguments>
        ✗step_data: ayout fileに記載された検証対象Stepデータ,
        rule_list: 検証対象のStep情報のうちmaterials or productsの情報を辞書型のリストにしたもの,
        layout: Layout file(Layoutオブジェクト),
        link_dir_path: link metadataのディレクトリパス(str)

    return:
        chain_link_dict: Step名をkey, Step情報をvalueにした辞書データ

    <Exceptions>
        SignatureVerificationError,
        ExecutingDiffCommandError,
        FormatError, RuleVerificationError
    """
    chain_link_dict = {}
    for rule in rule_list:
        if rule["rule_type"] == "match":
            match_name = rule["dest_name"]
            # matchのStep名をkeyにLayout fileからStep情報を取得
            name_list = list(step.name for step in layout.steps)
            index = name_list.index(match_name)
            step_data = layout.steps[index]

            match_link_dict = load_match_link(step_data, layout, link_dir_path)
            chain_link_dict[match_name] = match_link_dict

            # # 今回の開発Stepか過去の開発かどうかを判定
            if step_data.expected_materials:
                match_rule_list = get_rule_list(step_data, "materials")
                match_item_list = get_item_list(match_rule_list)

                materials_list = match_link_dict.materials.keys()

                if set(match_item_list) != set(materials_list):
                    sys.exit(step_data.name +
                             "LinkのmaterialsがLayout fileと一致しない")

            if step_data.expected_command:
                try:
                    link_command = match_link_dict.command
                    verify_command(link_command, step_data.expected_command)
                    print("command検証OK")
                except ExecutingDiffCommandError as e:
                    exit("commandの不一致", e)

            # products検証
            if step_data.expected_products:
                match_rule_list = get_rule_list(step_data, "products")
                match_item_list = get_item_list(match_rule_list)

                products_list = match_link_dict.products.keys()

                if set(match_item_list) != set(products_list):
                    exit(step_data.name + "LinkのproductsがLayout fileと一致しない")

    return chain_link_dict


def verify_chain_link(step_data, authorized_key, link_dir_path):
    """
    Link metadataのロードとロードしたLink metadataの検証、
    実行するStepのmaterialsの正しさを検証する

    <Arguments>
        step_data: layout fileに記載された検証対象Stepデータ,
        ✗rule_list: 検証対象のStep情報のうちmaterials or productsの情報を辞書型のリストにしたもの,
        ✗layout: Layout file(Layoutオブジェクト),
        authorized_key:step_dataに紐づく公開鍵情報
        link_dir_path: link metadataのディレクトリパス(str)

    return:
        chain_link_dict: Step名をkey, Step情報をvalueにした辞書データ

    <Exceptions>
        SignatureVerificationError,
        ExecutingDiffCommandError,
        FormatError, RuleVerificationError
    """
    # Link metadataをロード、署名検証し、Link metadata情報の辞書型データを返す
    match_link_dict = load_match_link(step_data, authorized_key, link_dir_path)

    if step_data.expected_materials:
        match_rule_list = get_rule_list(step_data, "materials")
        match_item_list = get_item_list(match_rule_list)

        materials_list = match_link_dict.materials.keys()

        if set(match_item_list) != set(materials_list):
            raise FileMismathError(f"""
{param_msg.ER_NO_STEP}{step_data.name}{param_msg.ER_DIFF}
{param_msg.ER_CMD2}{match_item_list}
{param_msg.ER_CMD3}{list(materials_list)}""")

    if step_data.expected_command:
        link_command = match_link_dict.command
        verify_command(link_command, step_data.expected_command)

    # products検証
    if step_data.expected_products:
        match_rule_list = get_rule_list(step_data, "products")
        match_item_list = get_item_list(match_rule_list)

        products_list = match_link_dict.products.keys()

        if set(match_item_list) != set(products_list):
            raise FileMismathError(f"""
{param_msg.ER_NO_STEP}{step_data.name}{param_msg.ER_DIFF}
{param_msg.ER_CMD2}{match_item_list}
{param_msg.ER_CMD3}{list(products_list)}""")

    return match_link_dict


def run_command(command_list):
    """
    run commandを実行するための関数

    <Arguments>
        command_list:
        Layout fileに記載されたexpected_commandのリスト

    <Exceptions>
        subprocess.CalledProcessError

    """

    try:
        subprocess.run(command_list, check=True, timeout=5)
        print(f"{command_list}が正常に実行されました。")
    except subprocess.CalledProcessError:
        exit(f"{command_list}の実行中にエラーが発生しました。")


def verify_command(command, expected_command):
    """
    commandを比較することが可能

    <Arguments>
        command:
        Link metadataに記載されたコマンドのリスト
        excepted_command:
        Layout fileに記載されたコマンドのリスト

    <Exceptions>
        ExecutingDiffCommandError

    """
    for i in range(len(command)):
        if set(command[i]) == set(expected_command[i]):
            pass
        else:
            raise ExecutingDiffCommandError(f"""{param_msg.ER_CMD1}
{param_msg.ER_CMD2}{expected_command}
{param_msg.ER_CMD3}{command}""")


# verifylib.verify_match_rule()をラップ
def verify_match_rule_with_alerts(
        rule_data,
        artifacts_queue,
        source_artifacts,
        links
):
    """
    <Purpose>
      Filters artifacts from artifact queue using rule pattern and optional
      rule source prefix and consumes them if there is a corresponding
      destination artifact, filtered using the same rule pattern and an
      optional rule destination prefix, and source and destination artifacts
      have matching hashes.

      NOTE: The destination artifacts are extracted from the links dictionary,
      using destination name and destination type from the rule data. Thesource
      artifacts could also be extracted from the links dictionary, but would
      require the caller to pass source name and source type, as those are not
      encoded in the rule. However, we choose to let the caller directly pass
      the relevant artifacts.


    <Arguments>
      rule_data:
              An unpacked "MATCH" rule (see in_toto.rulelib).

      artifacts_queue:
              Not yet consumed artifacts (paths only).


      source_artifacts:
              All artifacts of the source item (including hashes).

      links:
              A dictionary containing link metadata per step or inspection,
              e.g.:
              {
                <link name> : <Link object>,
                ...
              }

    <Exceptions>
      None.

    <Side Effects>
      None.

    <Returns>
      The set of consumed artifacts (paths only).

    """
    consumed = set()

    # The rule can only consume artifacts if the destination link exists
    dest_link = links.get(rule_data["dest_name"])
    if not dest_link:
        print(param_msg.WARN_1, rule_data["rule_type"], rule_data["pattern"],
              param_msg.NO_EXIST_LINK)
        return consumed

    # Extract destination artifacts from destination link
    dest_artifacts = getattr(dest_link, rule_data["dest_type"])

    # Filter part 1 - Filter artifacts using optional source prefix, and
    # subtract prefix before filtering with rule pattern (see filter part 2)
    # to prevent globbing in the prefix.
    if rule_data["source_prefix"]:
        filtered_source_paths = []
        # Add trailing slash to source prefix if it does not exist
        normalized_source_prefix = os.path.join(
            rule_data["source_prefix"], ""
        ).replace("\\", "/")

        for artifact_path in artifacts_queue:
            if artifact_path.startswith(normalized_source_prefix):
                filtered_source_paths.append(
                    artifact_path[len(normalized_source_prefix):]
                )

    else:
        filtered_source_paths = artifacts_queue

    # Filter part 2 - glob above filtered artifact paths
    filtered_source_paths = fnmatch.filter(
        filtered_source_paths, rule_data["pattern"]
    )

    # Iterate over filtered source paths and try to match the corresponding
    # source artifact hash with the corresponding destination artifact hash
    for path in filtered_source_paths:
        # If a source prefix was specified, we subtracted the prefix above
        # before globbing. We have to re-prepend the prefix in order to
        # retrieve the corresponding source artifact below.
        if rule_data["source_prefix"]:
            full_source_path = os.path.join(
                rule_data["source_prefix"], path
            ).replace("\\", "/")

        else:
            full_source_path = path

        # If a destination prefix was specified, the destination artifact
        # hould be queried with the full destination path, i.e. the prefix
        # joined with the globbed path.
        if rule_data["dest_prefix"]:
            full_dest_path = os.path.join(
                rule_data["dest_prefix"], path
            ).replace("\\", "/")

        else:
            full_dest_path = path

        # Extract source artifact hash dict
        # We know the source artifact is available, it is also in the queue
        source_artifact = source_artifacts[full_source_path]

        # 以下Warningを追加
        # Don't consume source artifact w/o corresponding dest artifact(bypath)
        try:
            dest_artifact = dest_artifacts[full_dest_path]
        except KeyError:
            print(param_msg.WARN_1, rule_data["rule_type"],
                  rule_data["pattern"], param_msg.NO_EXIST)
            continue

        # Don't consume source artifact w/o corresponding dest artifact(byhash)

        if source_artifact != dest_artifact:
            msg = param_msg.WARN_1+rule_data[
                "rule_type"]+rule_data["pattern"]+param_msg.DIFF_HASH
            print(msg)
            # 2025.09.24 nosho print_baner時のエラー例外処理追加
            try:
                banner.print_banner(
                    banner.BANNER_BAD_HASH_ERROR,
                    color=banner.WHITE+banner.DARK_BLUE_BG, text=msg)
            except Exception as e:
                print(f"verify_match rule banner failed: {e}")
            continue

        # Source and destination matched, consume artifact
        consumed.add(full_source_path)

    return consumed


def verify_modify_rule_with_alerts(
        rule_pattern,
        artifacts_queue,
        materials,
        products
):
    """
    <Purpose>
      Filters artifacts from artifacts queue using rule pattern and consumes
      them if they are in both the materials dict and in the products doct,
      but have different hashes, i.e. were modified.

    <Arguments>
      rule_pattern:
              A "MODIFY" rule pattern (see in_toto.rulelib).

      artifacts_queue:
              Not yet consumed artifacts (paths only).

      materials:
              All materials of an item (including hashes).

      products:
              All products of an item (including hashes).

    <Exceptions>
      None.

    <Side Effects>
      None.

    <Returns>
      The set of consumed artifacts (paths only).

    """
    # Filter queued artifacts using the rule pattern
    filtered_artifacts = fnmatch.filter(artifacts_queue, rule_pattern)

    # Filter filtered artifacts that are materials and products
    filtered_artifacts = (
        set(filtered_artifacts) & set(materials.keys()) & set(products.keys())
    )

    # Consume filtered artifacts that have different hashes
    consumed = set()
    # msg追加
    if not filtered_artifacts:
        print(param_msg.WARN_1, "modify", rule_pattern, param_msg.NO_EXIST)

    for path in filtered_artifacts:
        if materials[path] != products[path]:
            consumed.add(path)
        # msg追加
        else:
            print(param_msg.WARN_1, "modify",
                  rule_pattern, param_msg.NOT_CN)

    return consumed


class ExecutingDiffCommandError(Error):
    """Error when executing different commands"""


class FileMismathError(Error):
    """Error when there is a mismatch between Layout file and Link metadata"""


class BadHashError(Error):
    """"""


class WritingError(Error):
    """layout fileのmaterials/productsのアーティファクトルールの書き方に関するエラー"""
