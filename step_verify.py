"""
実行ディレクトリ: demo2/develop_repository
実行コマンド: python3 ../step_build.py

"""

from in_toto.models.metadata import Metadata
# from securesystemslib import interface
from in_toto import verifylib
import in_toto.settings
from collections import defaultdict
# 2024.11.06 in-totov3.0.0に合わせて変更
from securesystemslib.exceptions import FormatError, Error
# from securesystemslib.exceptions import FormatError, Error, BadHashError

import sys
import os
import subprocess
import traceback
import logging
import fnmatch
import in_toto.rulelib
from in_toto.runlib import in_toto_match_products, record_artifacts_as_dict
import in_toto.models.link
from in_toto.exceptions import (
    SignatureVerificationError,
    RuleVerificationError,
)
from in_toto.resolver import (
    RESOLVER_FOR_URI_SCHEME,
    DirectoryResolver,
    FileResolver,
    OSTreeResolver,
    Resolver,
)
import param_msg

LOG = logging.getLogger(__name__)
ORIGINAL_FUNCTION = record_artifacts_as_dict  # 元の関数を保存

# def verify_layout(stepname, metadata):
#     """
#     Step検証で利用する汎用的な関数
#     ・Layout file検証
#     ・Layout fileの指定したStepのexpected_materialsを確認できる

#     <Arguments>
#         stepname: Stepの検証を実行したいStep名
#         metadata: Layout file(Envelope型)

#     return:
#         Layout fileの指定したStepのexpected_materials情報

#     <Exceptions>
#         SignatureVerificationError
#         LayoutExpiredError

#     """
#     # Layout fileの署名検証に必要な公開鍵を取得
#     layout_key_dict = {}
#     layout_key_dict.update(
#         interface.import_publickeys_from_file(
#             ["../owner_ecu01/ecu01.pub"]             # 鍵のfile pathはlist型
#         )
#     )

#     # Layout fileの検証(署名, 有効期限)
#     verifylib.verify_metadata_signatures(metadata, layout_key_dict)
#     layout = metadata.get_payload()
#     # print("layout.steps: ", type(layout.steps), layout.steps)
#     verifylib.verify_layout_expiration(layout)


# 7.4 メソッド追加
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

    # ▲print("rule_list", rule_list)
    return rule_list


# 7.4 nosho 新規作成　rule_listからファイル情報を取り出しList化して返す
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
            break   # 7.22単体テスト後修正

    return item_list


# 6.21 nosho　Layout file検証とStep情報取得の処理を分けて記述
# 6.27 nosho 取得したいList毎に処理を分けて値を返すよう変更
# def get_step_data(step_data, itemname):
#     """
#     Layout file上の対象のStep情報について
#     artifacts情報（expected_materials, expected_products）,
#     command情報を取得する

#     <Arguments>
#         step_data: Stepの検証を実行したいStep情報
#         itemname: materials/productsのどちらか取得したいListの項目を指定

#     return:
#         item_list: itemnameに相当するデータのリスト

#     <Exceptions>
#         FormatError: Layout file上でartifactsルールの記述フォーマットの不正

#     """
#     item_list = []

#     if itemname == "materials":
#         items = step_data.expected_materials
#     elif itemname == "products":
#         items = step_data.expected_products
#     else:
#         # 2024.9.19 nosho exit()→sys.exit()に変更
#         # exit("意図しないitem名のためStep処理終了")
#         sys.exit("意図しないitem名のためStep処理終了")

#     for item in items:
#         # rule_dataは辞書型
#         rule_data = in_toto.rulelib.unpack_rule(item)
#         _type = rule_data["rule_type"]
#         pattern = rule_data["pattern"]
#         # disallowで指定するファイルはListに入れない
#         if _type != "disallow":
#             item_list.append(pattern)
#         else:
#             pass

#     return item_list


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
    # ▲Link metadataを取得
    # ▲2024.10.10 nosho 検証メッセージ追加
    # ▲2025.02.19 nosho msg見直し（レビュー記録表_20250218.xlsx L54）
    # ▲print(step_data.name, "Link metadata取得中")
    authorized_keyid = str(step_data.pubkeys[0])
    filename = in_toto.models.link.FILENAME_FORMAT.format(
        step_name=step_data.name, keyid=authorized_keyid
    )
    filepath = os.path.join(link_dir_path, filename)

    # ▲2024.10.16 nosho try-except文削除
    # ▲try:
    linkmetadata = Metadata.load(filepath)
    # ▲except (IOError, FileNotFoundError) as e:

    # ▲    exit(
    # ▲        "'%s':'%s' Link metadataが見つかりません ",
    # ▲        e,
    # ▲        step_data.name,
    # ▲    )
    # ▲2024.9.19 nosho exit()削除
    # ▲exit()
    # ▲2024.10.10 nosho 検証メッセージ追加
    # ▲2025.02.19 nosho msg見直し（レビュー記録表_20250218.xlsx L54）
    # ▲print(step_data.name, "Link metadata取得OK")

    # Link metadataの署名検証
    # ▲7.30 引数でauthorized_keyを渡す為不要に
    # ▲authorized_key = layout.keys.get(authorized_keyid)
    # ▲2024.10.10 nosho 検証メッセージ追加
    # ▲2025.02.19 nosho msg見直し（レビュー記録表_20250218.xlsx L54）
    # ▲print(step_data.name, "Link metadataの署名検証中")

    # ▲2024.10.16 nosho try-except文削除
    try:
        linkmetadata.verify_signature(authorized_key)
    # ▲2025.02.19 nosho msg見直し（レビュー記録表_20250218.xlsx L54）
    # ▲print(step_data.name, "Link metadataの署名検証OK")

    except SignatureVerificationError:
        print(param_msg.ERROR, step_data.name, param_msg.ER_LINK_SIG)
        sys.exit(1)
    # ▲    exit(
    #  ▲       "Skipping link. Broken link signature with keyid "
    #  ▲       "'%s' for step '%s'",
    # ▲        authorized_keyid,
    # ▲        step_data.name,
    # ▲    )

    match_link_dict = linkmetadata.get_payload()

    return match_link_dict


def get_chain_link_dict(rule_list, layout, link_dir_path):
    """
    7.11追記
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
    # 7.3 nosho rule_listのmaterialsルールの数分ループ
    chain_link_dict = {}
    for rule in rule_list:
        if rule["rule_type"] == "match":
            match_name = rule["dest_name"]
            # matchのStep名をkeyにLayout fileからStep情報を取得
            name_list = list(step.name for step in layout.steps)
            index = name_list.index(match_name)
            step_data = layout.steps[index]

            # 7.10 nosho Link metadataを辞書型で返す関数作成し、Step名をkeyにした辞書作成
            match_link_dict = load_match_link(step_data, layout, link_dir_path)
            chain_link_dict[match_name] = match_link_dict
            # print("chain_link_dict", chain_link_dict)

            # # 今回の開発Stepか過去の開発かどうかを判定
            # if step_data.expected_materials or step_data.expected_products:
            if step_data.expected_materials:
                # 7.10 nosho 今回の開発であれば, materilas検証を実行
                # 7.11 nosho link metadataとlayout fileのmaterialsのリストを取得
                match_rule_list = get_rule_list(step_data, "materials")
                match_item_list = get_item_list(match_rule_list)

                materials_list = match_link_dict.materials.keys()

                if set(match_item_list) != set(materials_list):
                    # 2024.9.19 nosho exit()→sys.exit()に変更
                    # exit(step_data.name + "LinkのmaterialsがLayout fileと一致しない")
                    sys.exit(step_data.name +
                             "LinkのmaterialsがLayout fileと一致しない")
                # print("pass1_materials")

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
                # print("products_list", products_list)

                if set(match_item_list) != set(products_list):
                    exit(step_data.name + "LinkのproductsがLayout fileと一致しない")
                # print("pass1_products")

    return chain_link_dict


def verify_chain_link(step_data, authorized_key, link_dir_path):
    """
    7.11追記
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
    # ▲7.3 nosho rule_listのmaterialsルールの数分ループ
    # ▲chain_link_dict = {}
    # ▲7.10 nosho Link metadataを辞書型で返す関数作成し、Step名をkeyにした辞書作成
    # ▲7.30 load_match_linkの引数変更（layout→authorized_key）
    # Link metadataをロード、署名検証し、Link metadata情報の辞書型データを返す
    match_link_dict = load_match_link(step_data, authorized_key, link_dir_path)
    # ▲chain_link_dict[match_name] = match_link_dict
    # ▲print("chain_link_dict", chain_link_dict)

    # # 今回の開発Stepか過去の開発かどうかを判定
    # ▲if step_data.expected_materials or step_data.expected_products:
    if step_data.expected_materials:
        # ▲2024.10.10 nosho 検証メッセージ追加
        # ▲2025.02.19 nosho msgの見直し（レビュー記録表_20250218.xlsx L54）
        # ▲print(step_data.name, "Link metadataのmaterialsがLayout file通りか検証中")
        # ▲7.10 nosho 今回の開発であれば, materilas検証を実行
        # ▲7.11 nosho link metadataとlayout fileのmaterialsのリストを取得
        match_rule_list = get_rule_list(step_data, "materials")
        match_item_list = get_item_list(match_rule_list)

        materials_list = match_link_dict.materials.keys()

        if set(match_item_list) != set(materials_list):
            # ▲2024.9.19 nosho exit()→sys.exit()に変更
            # ▲exit(step_data.name + "LinkのmaterialsがLayout fileと一致しない")
            # ▲sys.exit(step_data.name +
            # ▲         " Link metadataのmaterialsがLayout fileと一致しない")
            # ▲2024.10.15 nosho Error作成
            raise FileMismathError(f"""
{param_msg.ER_NO_STEP}{step_data.name}{param_msg.ER_DIFF}
{param_msg.ER_CMD2}{match_item_list}
{param_msg.ER_CMD3}{list(materials_list)}""")
        # ▲print("pass1_materials")
        # ▲2024.10.10 nosho 検証メッセージ追加
        # ▲2025.02.19 nosho msgの見直し（レビュー記録表_20250218.xlsx L54）
        # ▲else:
        # ▲    print(step_data.name, "Link metadataのmaterialsがLayout fileと一致")

    if step_data.expected_command:
        # ▲2024.10.10 nosho 検証メッセージ追加
        # ▲2025.02.19 nosho msgの見直し（レビュー記録表_20250218.xlsx L54）
        # ▲print(step_data.name, "Link metadataのcommandがLayout file通りか検証中")
        # ▲2024.10.23 nosho try文削除
        # ▲try:
        link_command = match_link_dict.command
        verify_command(link_command, step_data.expected_command)
        # ▲2025.02.19 nosho msgの見直し（レビュー記録表_20250218.xlsx L54）
        # ▲print("command検証OK")
        # ▲except ExecutingDiffCommandError as e:
        # ▲    exit("commandの不一致", e)

    # products検証
    if step_data.expected_products:
        # ▲2024.10.10 nosho 検証メッセージ追加
        # ▲2025.02.19 nosho msgの見直し（レビュー記録表_20250218.xlsx L54）
        # ▲print(step_data.name, "Link metadataのproductsがLayout file通りか検証中")
        match_rule_list = get_rule_list(step_data, "products")
        match_item_list = get_item_list(match_rule_list)

        products_list = match_link_dict.products.keys()

        if set(match_item_list) != set(products_list):
            # ▲2024.9.19 nosho exit()→sys.exit()に変更
            # ▲exit(step_data.name + "LinkのproductsがLayout fileと一致しない")
            # ▲sys.exit(step_data.name +
            # ▲         " Link metadataのproductsがLayout fileと一致しない")
            # ▲2024.10.15 nosho Error作成
            raise FileMismathError(f"""
{param_msg.ER_NO_STEP}{step_data.name}{param_msg.ER_DIFF}
{param_msg.ER_CMD2}{match_item_list}
{param_msg.ER_CMD3}{list(products_list)}""")
        # ▲print("pass1_products")
        # ▲2024.10.10 nosho 検証メッセージ追加
        # ▲2025.02.19 nosho msgの見直し（レビュー記録表_20250218.xlsx L54）
        # ▲else:
        # ▲    print(step_data.name, "Link metadataのproductsがLayout fileと一致")
    # ▲2025.02.19 nosho msgの見直し（レビュー記録表_20250218.xlsx L54）
    # ▲print(step_data.name, "Link metadataの検証OK")

    return match_link_dict


# def verify_match_products(rule, chain_link_dict):
#     """
#     7.26 nosho
#     matchルールで指定されたruleの検証をする

#     <Arguments>
#         rule: matchルール1つ分のList
#         chain_link_dict: Step名をkeyにもつLink metadataの辞書

#     return:

#     <Exceptions>
#         BadHashError
#     """
#     consumed = set()

#     link = chain_link_dict[rule["dest_name"]]
#     paths = [rule["pattern"]]
#     lstrip_paths = None
#     if rule["source_prefix"]:
#         paths = rule["source_prefix"] + rule["pattern"]
#         lstrip_paths = [rule["source_prefix"]]

#     # print("verify_match_products.paths", paths)

#     only_products, not_in_products, differ = in_toto_match_products(
#         link,
#         paths=paths,
#         exclude_patterns=None,
#         lstrip_paths=lstrip_paths,
#     )

#     if only_products or not_in_products or differ:
#         print("Local artifacts don't match products in passed link.")
#         # for name in only_products:
#         #     print(f"Only in products: {name}")

#         for name in not_in_products:
#             print(f"Not in products: {name}")

#         for name in differ:
#             print(f"Hashes differ: {name}")
#             raise BadHashError(
#                 "ハッシュ値が不一致"
#             )

#     consumed.add(rule["pattern"])

    # return consumed


# def verify_item_rules(step_data, type, rule_list, chain_link_dict):
#     """
#     7.12 nosho
#     アーティファクトルールの検証を行う

#     <Arguments>
#         step_data: Link metadataを取得したいStep情報
#         type: materials or products
#         rule_list: 検証対象のStep情報のうち
#                     materials or productsの情報を辞書型のリストにしたもの
#         chain_link_dict: 検証に必要なStep名をkeyに持つLink metadataの辞書データ

#     return:

#     <Exceptions>
#         FormatError, RuleVerificationError
#     """
#     # typeがmaterials/products以外ならエラー
#     if type not in ["materials", "products"]:
#         raise FormatError(
#             "Argument 'type' of function 'verify_item_rules' has to be "
#             "one of 'materials' or 'products'. Got: '{}'".format(type)
#         )

#     # 検証で使用する値をセット
#     materials_dict = chain_link_dict[step_data.name].materials
#     products_dict = chain_link_dict[step_data.name].products

#     materials_paths = set(materials_dict.keys())
#     products_paths = set(products_dict.keys())

#     artifacts = getattr(chain_link_dict[step_data.name], type)
#     artifacts_queue = set(artifacts.keys())

#     # ritchなエラーメッセージのためのセット
#     verifylib.RULE_TRACE.clear()
#     verifylib.RULE_TRACE["source_name"] = step_data.name
#     verifylib.RULE_TRACE["source_type"] = type
#     verifylib.RULE_TRACE["materials"] = list(materials_dict)
#     verifylib.RULE_TRACE["products"] = list(products_dict)
#     verifylib.RULE_TRACE["trace"] = []

#     # 各アーティファクトルールの検証
#     for rule in rule_list:
#         LOG.info("Verifying '%s'...", " ".join(rule))

#         _type = rule["rule_type"]
#         pattern = rule["pattern"]

#         consumed = set()

#         if _type == "match":
#             """
#             7.26 nosho mutchルールの処理を変更
#             consumed = verifylib.verify_match_rule(
#                 rule, artifacts_queue, artifacts, chain_link_dict
#             )
#             """
#             consumed = verify_match_products(rule, chain_link_dict)

#         elif _type == "create":
#             consumed = verifylib.verify_create_rule(
#                 pattern, artifacts_queue, materials_paths, products_paths
#             )

#         elif _type == "delete":
#             consumed = verifylib.verify_delete_rule(
#                 pattern, artifacts_queue, materials_paths, products_paths
#             )

#         elif _type == "modify":
#             consumed = verifylib.verify_modify_rule(
#                 pattern, artifacts_queue, materials_dict, products_dict
#             )

#         elif _type == "allow":
#             consumed = verifylib.verify_allow_rule(pattern, artifacts_queue)

#         # It's up to the "disallow" and "require" rule to raise an error if
#         # artifacts were not consumed as intended
#         elif _type == "disallow":
#             verifylib.verify_disallow_rule(pattern, artifacts_queue)

#         elif _type == "require":
#             verifylib.verify_require_rule(pattern, artifacts_queue)

#         else:  # pragma: no cover (unreachable)
#             raise FormatError(
#                 "Invaldid rule type '{}'.".format(_type)
#             )

#         artifacts_queue -= consumed

#         verifylib.RULE_TRACE["trace"].append(
#             {"rule": rule, "queue": list(artifacts_queue)}
#         )


# def verify_step_materials(rule_list, item_list, layout, link_dir_path):
#     """
#     Step検証で利用する汎用的な関数②
#     ・Link metadataのロード
#     ・ロードしたLink metadata検証
#     ・実行するStepのLayout fileのmaterials検証

#     <Arguments>
#     ✗step_data: 検証対象のStep情報
#     rule_list: 検証対象のStep情報のうち
#                materials or productsを辞書型のListにしたもの
#     item_list: rule_listで指定されたファイル名のリスト
#     ✗link: 仮のLink metadata情報（Metablock型） →なし
#     layout: Layout file（layout型）
#     link_dir_path: Link metadataのディレクトリパス

#     return:
#         chain_link_dict

#     <Exceptions>
#         SignatureVerificationError
#         ExecutingDiffCommandError
#         FormatError
#         RuleVerificationError
#         FileNotFoundError
#         BadHashError

#     """
#     # 7.30 in_toto_match_products()を利用する方向で修正
#     chain_link_dict = {}
#     consumed = set()
#     items = set(item_list)
#     # print("items", items)
#     verifylib.RULE_TRACE["source_type"] = "materials"

#     for rule in rule_list:
#         if rule["rule_type"] == "match":
#             match_name = rule["dest_name"]
#             # matchのStep名をkeyにLayout fileからStep情報を取得
#             name_list = list(step.name for step in layout.steps)
#             index = name_list.index(match_name)
#             match_step_data = layout.steps[index]

#             # 7.30 公開鍵を取得
#             authorized_keyid = str(match_step_data.pubkeys[0])
#             authorized_key = layout.keys.get(authorized_keyid)

#             # 7.11 chain_link_dictを取得
#             # 7.30 引数を変更layout→authorized_keyの公開鍵へ
#             # 2024.10.10 nosho 検証メッセージ追加
#             print("MATCHルールで指定された", match_name, "のLink metadata検証中")
#             match_link_dict = verify_chain_link(
#                 match_step_data,
#                 # layout,
#                 authorized_key,
#                 link_dir_path
#             )

#             chain_link_dict[match_name] = match_link_dict
#             # print("verify_step_materials.match_link_dict", match_link_dict)

#             # 7.30 in_toto_match_productsを利用
#             # 2024.10.10 nosho 検証メッセージ追加
#             print("artifacts", rule["pattern"], "が", match_name,
#                   "のLink metadataのproductsとMATCHしているか検証中")
#             current = os.getcwd()
#             current_path = current + "/"
#             # print("カレントディレクトリ", current_path)
#             filepath = [current_path + rule["pattern"]]
#             # print("filepath", filepath)
#             only_products, not_in_products, differ = in_toto_match_products(
#                 link=match_link_dict,
#                 paths=filepath,     # list
#                 lstrip_paths=[current_path]   # list
#             )

#             # 7.31 in-toto-match-productsの戻り値に対するエラーを実装
#             if not_in_products or differ:
#                 # print("Local artifacts don't match products in passed link.")
#                 # for name in only_products:
#                 #     print(f"Only in products: {name}")

#                 for name in not_in_products:
#                     print(f"Not in products: {name}")
#                     print("artifacts", name, "が", match_name,
#                           "のLink metadataに存在しません")
#                     raise FileNotFoundError(
#                         # "指定されたファイルが", match_name, "のLink metadataに存在しません"
#                     )
#                 for name in differ:
#                     # print(f"Hashes differ: {name}")
#                     print(name, "とLink metadataに記載された",
#                           name, "のハッシュが一致しません")
#                     raise BadHashError(
#                         rule["pattern"], match_link_dict.products.keys()
#                     )
#             else:
#                 print(rule["pattern"], "のMATCH検証OK")
#             consumed = set([rule["pattern"]])

#         # 7.31 matchルール以外のルールの処理を追記
#         elif rule["rule_type"] == "create" or rule["rule_type"] == "modify":
#             print("materialsに", rule["rule_type"], "は存在しないためスキップ")
#             continue

#         elif rule["rule_type"] == "delete" or rule["rule_type"] == "require":
#             if os.path.exists(rule["pattern"]):
#                 consumed = set([rule["pattern"]])
#                 print("delete.consumed", consumed)
#             else:
#                 raise FileNotFoundError(
#                     "Step実行に必要なファイルが存在しません"
#                 )
#         elif rule["rule_type"] == "allow":
#             if os.path.exists(rule["pattern"]):
#                 consumed = set([rule["pattern"]])
#             else:
#                 print("指定されたファイルが存在しません")
#         elif rule["rule_type"] == "disallow":
#             filtered_artifacts = fnmatch.filter(items, rule["pattern"])

#             if filtered_artifacts:
#                 print("consumed", consumed)
#                 print("items(item_list)", items)
#                 raise RuleVerificationError(
#                     "materialsのファイルリストに意図しないファイルが存在する"
#                 )
#         else:
#             raise FormatError(
#                 "Invaldid rule type '{}'.".format(rule["rule_type"])
#             )

#         items -= consumed
#         # print("consumed", consumed)
#         # print("items(item_list)", items)
#     print("step_verify.materials検証OK")
#     return chain_link_dict

    """7.26 仮Link作成しないため削除
    # 7.9 nosho 仮LinkをLink型に変換
    unfinished_data = link.get_payload()
    chain_link_dict[step_data.name] = unfinished_data
    print("chain_link_dict", chain_link_dict)
    """
    """7.30 in_toto_match_products()を利用するため下記削除
    try:
        verify_item_rules(
            step_data,
            "materials",
            rule_list,
            chain_link_dict
        )
    except FormatError as e:
        t = traceback._format_final_exc_line(type(e), e)
        exit(t)

    except RuleVerificationError as e:
        t = traceback._format_final_exc_line(type(e), e)
        exit(t)
    """


# def verify_step_products(step_data, rule_list, link, layout, link_dir_path):
#     """
#     6.12 nosho
#     Stepで作成したLink metadataに対して、
#     Layout file通りにproductsが作成されたかを確認する

#     <Arguments>
#     step_data: 検証対象のStep情報（Layout型）
#     rule_list: 検証対象のStep情報のうち
#                 materials or productsの情報を辞書型のリストにしたもの,
#     link: 作成したLink metadata（Metablock型）
#     layout: Layout file（Layout型)
#     link_dir_path: link metadataのディレクトリパス(str)

#     return:

#     <Exceptions>
#         SignatureVerificationError
#         ExecutingDiffCommandError
#         FormatError
#         RuleVerificationError

#     """
#     # Link metadataの署名検証
#     authorized_keyid = str(step_data.pubkeys[0])
#     authorized_key = layout.keys.get(authorized_keyid)
#     try:
#         link.verify_signature(authorized_key)
#         print(step_data.name, "Link metadataの署名検証OK")

#     except SignatureVerificationError:
#         exit(
#             "Skipping link. Broken link signature with keyid "
#             "'%s' for step '%s'",
#             authorized_keyid,
#             step_data.name,
#         )

#     # command検証
#     finished_data = link.get_payload()
#     # 2024.10.23 nosho try文なくす
#     # try:
#     verify_command(finished_data.command, step_data.expected_command)

#     # except ExecutingDiffCommandError as e:
#     #     exit("commandの不一致", e)

#     chain_link_dict = get_chain_link_dict(
#         rule_list,
#         layout,
#         link_dir_path
#         )

#     chain_link_dict[step_data.name] = finished_data

#     try:
#         verify_item_rules(
#             step_data,
#             "products",
#             rule_list,
#             chain_link_dict
#         )

#     except FormatError as e:
#         t = traceback._format_final_exc_line(type(e), e)
#         exit(t, type(t))

#     except RuleVerificationError as e:
#         t = traceback._format_final_exc_line(type(e), e)
#         exit(t, type(t))

#     print("step_verify.products検証OK")

    # for step in layout.steps:
    #     if step.name == stepname:
    #         # 6.24追記　nosho productsの記載がない場合に検証スキップする
    #         if step.expected_products:
    #             # 7.9 nosho execute_stepへ処理を以降
    #             # keyid = str(step.pubkeys[0])
    #             # filename = in_toto.models.link.FILENAME_FORMAT.format(
    #             #     step_name=step.name, keyid=keyid
    #             # )
    #             # filepath = os.path.join(link_dir_path, filename)

    #             # try:
    #             #     metadata = Metadata.load(filepath)
    #             #     finished_link = metadata.get_payload()
    #             # except IOError as e:
    #             #     exit("指定したLink metadataが存在しません", e)

    #             # 6.13 nosho 追記：Link metadataの署名検証
    #             authorized_key = layout.keys.get(keyid)
    #             try:
    #                 metadata.verify_signature(authorized_key)
    #                 print(step.name, "Link metadataの署名検証OK")

    #             except SignatureVerificationError as e:
    #                 exit("署名検証エラー", filepath, e)

    #             except KeyExpirationError as e:     # gpg用エラーいらん
    #                 exit("Skipping link. %s", e)
    #         else:
    #             exit("productsに記載がないためproducts検証終了")

    #         # command検証
    #         expected_command = step.expected_command
    #         command = link.command
    #         try:
    #             verify_command(command, expected_command)
    #         except ExecutingDiffCommandError as e:
    #             t = traceback._format_final_exc_line(type(e), e)
    #             exit(t)

    #         # アーティファクトルール検証
    #         fn_link_dict = {}
    #         fn_link_dict[step.name] = link
    #         # { <step名> : <link dictオブジェクト> }の形
    #         try:
    #             verifylib.verify_item_rules(
    #                 step.name, "products", step.expected_products
    #                     , fn_link_dict
    #             )
    #         except FormatError as e:
    #             t = traceback._format_final_exc_line(type(e), e)
    #             exit(t)

    #         except RuleVerificationError as e:
    #             t = traceback._format_final_exc_line(type(e), e)
    #             exit(t)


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
    # ▲7.11 nosho list型からset型へ変換して比較する
    # ▲2025.02.19 nosho msgの見直し（レビュー記録表_20250218.xlsx L54）
    # ▲→に伴う変更（msg削除するとif文の中の処理がなくなる）
    if set(command) == set(expected_command):
        # if set(command) != set(expected_command):
        # ▲2025.02.19 nosho msgの見直し（レビュー記録表_20250218.xlsx L54）
        # print("commandの一致")
        pass
    else:
        # ▲2024.10.23 nosho コメントを日本語に変更
        raise ExecutingDiffCommandError(f"""{param_msg.ER_CMD1}
{param_msg.ER_CMD2}{expected_command}
{param_msg.ER_CMD3}{command}""")


# def verify_match_artifacts_rule(
#     # 2025.02.21 nosho 関数名変更(関数名がかぶっていたため)
#         rule,
#         artifacts_dict,
#         match_link_dict,
# ):
#     """
#     リファクタリング後のmatchルール検証
#     verify_match_ruleをベースに実装
#     Link metadata(Linkオブジェクト)の辞書（chain_link_dict）を使用しない

#     <Arguments>
#       rule: (rule_data)
#         An unpacked "MATCH" rule (see in_toto.rulelib).

#       artifacts_dict:
#         MATCHで指定されたファイルのハッシュ(ファイル名とハッシュの辞書)
#             (artifacts_queue:
#                     Not yet consumed artifacts (paths only).)

#             (source_artifacts:
#                     All artifacts of the source item (including hashes).)

#       match_link_dict: (links)
#         MATCHで指定されたStepに紐づくLink metadataデータ（辞書）
#         A dictionary containing link metadata per step or inspection, e.g.:
#         {
#             <link name> : <Link object>,
#             ...
#         }

#     <return>
#         matchルール検証をパスしたファイル名

#     """
#     consumed = set()
#     # 2025.2.10 nosho matchで指定されたファイルのハッシュからファイルのみを取得
#     artifacts = set(artifacts_dict.keys())

#     # ▲2025.02.10 nosho matchで指定されたStep情報は引数で渡されるため取得処理は省略
#     # ▲The rule can only consume artifacts if the destination link exists
#     # ▲dest_link = links.get(rule_data["dest_name"])
#     # ▲if not dest_link:
#     # 2025.02.10 nosho matchルールに紐づくLink metadataがなければ検証不可
#     if not match_link_dict:
#         return consumed

#     # ▲Extract destination artifacts from destination link
#     dest_artifacts = getattr(match_link_dict, rule["dest_type"])

#     # ▲Filter part1-Filter artifacts using optional source prefix, and subtract
#     # ▲prefix before filtering with rule pattern (see filter part 2) to prevent
#     # ▲globbing in the prefix.
#     if rule["source_prefix"]:
#         filtered_source_paths = []
#         # Add trailing slash to source prefix if it does not exist
#         normalized_source_prefix = os.path.join(
#             rule["source_prefix"], ""
#         ).replace("\\", "/")

#         for artifact_path in artifacts:
#             if artifact_path.startswith(normalized_source_prefix):
#                 filtered_source_paths.append(
#                     artifact_path[len(normalized_source_prefix):]
#                 )
#     else:
#         filtered_source_paths = artifacts

#     # ▲Filter part 2 - glob above filtered artifact paths
#     filtered_source_paths = fnmatch.filter(
#         filtered_source_paths, rule["pattern"]
#     )

#     # ▲Iterate over filtered source paths and try to match the corresponding
#     # ▲source artifact hash with the corresponding destination artifact hash
#     for path in filtered_source_paths:
#         # ▲If a source prefix was specified, we subtracted the prefix above
#         # ▲before globbing. We have to re-prepend the prefix in order to
#         # ▲retrieve the corresponding source artifact below.
#         if rule["source_prefix"]:
#             full_source_path = os.path.join(
#                 rule["source_prefix"], path
#             ).replace("\\", "/")

#         else:
#             full_source_path = path

#         if rule["dest_prefix"]:
#             full_dest_path = os.path.join(
#                 rule["dest_prefix"], path
#             ).replace("\\", "/")

#         else:
#             full_dest_path = path

#         # ▲Extract source artifact hash dict
#         # ▲We know the source artifact is available, it is also in the queue
#         source_artifact = artifacts_dict[full_source_path]

#         # ▲Don't consume source artifact w/o corresponding dest artifact(path
#         try:
#             dest_artifact = dest_artifacts[full_dest_path]
#         except KeyError:
#             continue

#         # ▲Don't consume source artifact w/o corresponding dest artifact(hash
#         if source_artifact != dest_artifact:
#             # ▲2025.02.10 nosho 今回はハッシュエラーを出力する→出力しない
#             continue
#             # ▲raise BadHashError

#         # ▲Source and destination matched, consume artifact
#         consumed.add(full_source_path)

#     return consumed


# 2025.03.11 nosho verifylib.record_artifacts_as_dict()をラップ
# def record_artifacts_as_dict_no_hash(artifacts, *args, **kwargs):
#     result = ORIGINAL_FUNCTION(artifacts, *args, **kwargs)  # 元の関数を実行
#     for key in result:
#         result[key] = {"sha256": None}  # ハッシュ情報を削除
#     return result


# 2025.03.11 nosho verifylib.verify_match_rule()をラップ
def verify_match_rule_with_alerts(rule_data, artifacts_queue, source_artifacts, links):
    """
    <Purpose>
      Filters artifacts from artifact queue using rule pattern and optional rule
      source prefix and consumes them if there is a corresponding destination
      artifact, filtered using the same rule pattern and an optional rule
      destination prefix, and source and destination artifacts have matching
      hashes.

      NOTE: The destination artifacts are extracted from the links dictionary,
      using destination name and destination type from the rule data. The source
      artifacts could also be extracted from the links dictionary, but would
      require the caller to pass source name and source type, as those are not
      encoded in the rule. However, we choose to let the caller directly pass the
      relevant artifacts.


    <Arguments>
      rule_data:
              An unpacked "MATCH" rule (see in_toto.rulelib).

      artifacts_queue:
              Not yet consumed artifacts (paths only).


      source_artifacts:
              All artifacts of the source item (including hashes).

      links:
              A dictionary containing link metadata per step or inspection, e.g.:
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

    # Filter part 1 - Filter artifacts using optional source prefix, and subtract
    # prefix before filtering with rule pattern (see filter part 2) to prevent
    # globbing in the prefix.
    if rule_data["source_prefix"]:
        filtered_source_paths = []
        # Add trailing slash to source prefix if it does not exist
        normalized_source_prefix = os.path.join(
            rule_data["source_prefix"], ""
        ).replace("\\", "/")

        for artifact_path in artifacts_queue:
            if artifact_path.startswith(normalized_source_prefix):
                filtered_source_paths.append(
                    artifact_path[len(normalized_source_prefix) :]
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
        # If a source prefix was specified, we subtracted the prefix above before
        # globbing. We have to re-prepend the prefix in order to retrieve the
        # corresponding source artifact below.
        if rule_data["source_prefix"]:
            full_source_path = os.path.join(
                rule_data["source_prefix"], path
            ).replace("\\", "/")

        else:
            full_source_path = path

        # If a destination prefix was specified, the destination artifact should
        # be queried with the full destination path, i.e. the prefix joined with
        # the globbed path.
        if rule_data["dest_prefix"]:
            full_dest_path = os.path.join(
                rule_data["dest_prefix"], path
            ).replace("\\", "/")

        else:
            full_dest_path = path

        # Extract source artifact hash dict
        # We know the source artifact is available, it is also in the queue
        source_artifact = source_artifacts[full_source_path]

        # Don't consume source artifact w/o corresponding dest artifact (by path)
        try:
            dest_artifact = dest_artifacts[full_dest_path]
        except KeyError:
            print(param_msg.WARN_1, rule_data["rule_type"], rule_data["pattern"],
                  param_msg.NO_EXIST)
            continue

        # Don't consume source artifact w/o corresponding dest artifact (by hash)
        if source_artifact != dest_artifact:
            print(param_msg.WARN_1, rule_data["rule_type"], rule_data["pattern"],
                  param_msg.DIFF_HASH)
            continue

        # Source and destination matched, consume artifact
        consumed.add(full_source_path)

    return consumed


def verify_modify_rule_with_alerts(rule_pattern, artifacts_queue, materials, products):
    """
    <Purpose>
      Filters artifacts from artifacts queue using rule pattern and consumes them
      if they are in both the materials dict and in the products doct, but have
      different hashes, i.e. were modified.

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
