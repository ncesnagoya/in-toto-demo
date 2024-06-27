"""
実行ディレクトリ: demo2/develop
実行コマンド: python3 ../step_build.py

"""

from in_toto.models.metadata import Metadata
from securesystemslib import interface
from in_toto import verifylib
from securesystemslib.exceptions import FormatError, Error

import os
import subprocess
import traceback
import in_toto.rulelib
import in_toto.models.link
from in_toto.exceptions import (
    SignatureVerificationError,
    RuleVerificationError,
)
from in_toto.models.link import UNFINISHED_FILENAME_FORMAT
from securesystemslib.gpg.exceptions import KeyExpirationError


def verify_layout(stepname, metadata):
    """
    Step検証で利用する汎用的な関数
    ・Layout file検証
    ・Layout fileの指定したStepのexpected_materialsを確認できる

    <Arguments>
        stepname: Stepの検証を実行したいStep名
        metadata: Layout file(Envelope型)

    return:
        Layout fileの指定したStepのexpected_materials情報

    <Exceptions>
        SignatureVerificationError
        LayoutExpiredError

    """
    # Layout fileの署名検証に必要な公開鍵を取得
    layout_key_dict = {}
    layout_key_dict.update(
        interface.import_publickeys_from_file(
            ["../project_owner/owner.pub"]             # 鍵のfile pathはlist型
        )
    )

    # Layout fileの検証(署名, 有効期限)
    verifylib.verify_metadata_signatures(metadata, layout_key_dict)
    layout = metadata.get_payload()
    # print("layout.steps: ", type(layout.steps), layout.steps)
    verifylib.verify_layout_expiration(layout)


# 6.21 nosho　Layout file検証とStep情報取得の処理を分けて記述
# 6.27 nosho 取得したいList毎に処理を分けて値を返すよう変更
def get_step_data(stepname, layout, itemname):
    """
    Layout file上の対象のStep情報について
    artifacts情報（expected_materials, expected_products）,
    command情報を取得する

    <Arguments>
        stepname: Stepの検証を実行したいStep名
        metadata: Layout file(Layout型)
        itemname: materials/products, commandのいずれか取得したいListの項目を指定

    return:
        item_list: itemnameに相当するデータのリスト

    <Exceptions>
        FormatError: Layout file上でartifactsルールの記述フォーマットの不正

    """
    item_list = []
    # products_list = []
    # Code Stepのexpected_materialsのルール情報を取得
    for step in layout.steps:
        if step.name == stepname:
            # materials/productsのルールの記載がなければStepを実行しない
            if step.expected_materials or step.expected_products:
                materials_rules = step.expected_materials
                products_rules = step.expected_products

                # 6.24 nosho command情報がない場合はStepを実行しない
                if step.expected_command:

                    # 6.27 itemnameによって返すList情報を変える
                    # materias/productsは各ファイル名のListを返したい
                    if itemname == "materials":
                        for rule in materials_rules:
                            # rule_dataは辞書型
                            rule_data = in_toto.rulelib.unpack_rule(rule)
                            _type = rule_data["rule_type"]
                            pattern = rule_data["pattern"]
                            # disallowで指定するファイルはListに入れない
                            if _type != "disallow":
                                item_list.append(pattern)
                            else:
                                pass

                    elif itemname == "products":
                        for rule in products_rules:
                            rule_data = in_toto.rulelib.unpack_rule(rule)
                            _type = rule_data["rule_type"]
                            pattern = rule_data["pattern"]
                            if _type != "disallow":
                                item_list.append(pattern)
                            else:
                                pass

                    elif itemname == "command":
                        item_list = step.expected_command

                    else:
                        exit("materials/products, command以外の指定された項目は存在しません")

                else:
                    exit("command情報なしStepの処理終了")
            else:
                # 6/13 nohso エラーは削除　exit()追記
                # raise EndOfStep(
                #   "過去に実行したStepであり、今回の開発対象外のStepのため終了"
                # )
                exit("materials/products情報なしStepの処理終了")

            return item_list


def verify_step_materials(stepname, layout, link_dir_path):
    """
    Step検証で利用する汎用的な関数②
    ・Link metadataのロード
    ・ロードしたLink metadata検証
    ・実行するStepのLayout fileのmaterials検証

    <Arguments>
    stepname: 実行したいStepの名前
    layout: Layout file（layout型）
    link_dir_path: Link metadataのディレクトリパス

    return: -

    <Exceptions>
        SignatureVerificationError
        ExecutingDiffCommandError
        FormatError
        RuleVerificationError

    """
    up_to_steps = []
    up_to_steps_dict = {}
    for step in layout.steps:
        up_to_steps.append(step.name)
        up_to_steps_dict[step.name] = step

        if step.name == stepname:
            print("step.expected_materials", step.expected_materials)
            # 6.24 nosho materialsに記載があるかを確認（ない場合も想定）
            if step.expected_materials:

                """
                6.12 nosho  仮で作成したLink metadataを取得
                仮Link metadataの命名規則はUNFINISHED_FILENAME_FORMAT.format()
                参考: verifylib.load_links_for_layout()
                """
                keyid = str(step.pubkeys[0])
                unfinished_fn = UNFINISHED_FILENAME_FORMAT.format(
                    step_name=step.name, keyid=keyid
                )
                un_dir_path: str = "./"
                unfinished_path = os.path.join(un_dir_path, unfinished_fn)
                try:
                    unfinished_link = Metadata.load(unfinished_path)
                except IOError:
                    # 6.12 nosho exit()追記、return文削除
                    exit("仮のLink metadataが見つかりません")

                # 取得した仮 Link metadataをjson形式に変換
                unfinished_data = unfinished_link.get_payload()

            else:
                exit("materialsに記載がないためmaterials検証終了")

            """
            6.12 nosho
            Layout fileのにおいて指定したStep以前のすべてのLink metadataをロードし、
            署名検証を行う
            後のアーティファクトルール検証で利用するために、
            step名とそのStepのLink metadataの情報を辞書型にした値を設定する
            """
            links_per_step = {}
            steps_metadata = {}
            link_dict = {}

            for up_to_step in up_to_steps:
                # 6.13 nosho 指定したStepより以前のデータがない場合に処理を抜けれるように追記
                if up_to_step != stepname:
                    # Code step 以前のすべてのLink metadataをロード
                    prev_step = up_to_steps_dict[up_to_step]
                    authorized_keyid = str(prev_step.pubkeys[0])
                    filename = in_toto.models.link.FILENAME_FORMAT.format(
                        step_name=up_to_step, keyid=authorized_keyid
                    )
                    filepath = os.path.join(link_dir_path, filename)

                    try:
                        linkmetadata = Metadata.load(filepath)
                        artifact_link = linkmetadata.get_payload()

                        step_name = prev_step.name
                        links_per_step[authorized_keyid] = artifact_link
                        steps_metadata[step_name] = links_per_step
                        # steps_metadata = {<step名> : {keyid : <linkオブジェクト>}}
                        link_dict[up_to_step] = artifact_link
                        # chain_link_dict = {<step名> : <linkオブジェクト>}

                    except IOError:
                        exit(up_to_step, "link metadata dose not exist.")

                    # Link metadataの署名検証
                    authorized_key = layout.keys.get(authorized_keyid)
                    try:
                        linkmetadata.verify_signature(authorized_key)
                        print(up_to_step, "Link metadataの署名検証OK")

                    except SignatureVerificationError:
                        exit(
                            "Skipping link. Broken link signature with keyid "
                            "'%s' for step '%s'",
                            authorized_keyid,
                            step_name,
                        )   # Link metadataのファイル名表示、そのどこにエラーがあるのかを表示させる

                    except KeyExpirationError as e:     # gpg用エラーいらん
                        exit("Skipping link. %s", e)

                    """
                    6.12 nosho
                    Layout file上でmaterials/productsの記載があるStepのLink metadataであれば
                    commandとmaterials/products検証を行う
                    """
                    materials = prev_step.expected_materials
                    products = prev_step.expected_products
                    if materials or products:
                        # command検証
                        expected_command = prev_step.expected_command
                        command = artifact_link.command
                        try:
                            verify_command(command, expected_command)
                        except ExecutingDiffCommandError as e:
                            exit("commandの不一致", e)

                        # materials/productsの検証
                        try:
                            verifylib.verify_item_rules(
                                step_name, "materials", materials, link_dict
                            )
                            print("pass1_materials")
                            verifylib.verify_item_rules(
                                step_name, "products", products, link_dict
                            )
                            print("pass2_products")

                        except FormatError as e:
                            t = traceback._format_final_exc_line(type(e), e)
                            exit(t, type(t))

                        except RuleVerificationError as e:
                            t = traceback._format_final_exc_line(type(e), e)
                            exit(t, type(t))

                    print("step_verify.今回の開発で作成したLink metadata検証OK")
                else:
                    print("既存のLink metadataのため検証skip")
            else:
                print(up_to_step, "Step以前にLink metadataが存在しないためスキップ")

            # 現在のStepのmaterials検証
            unfinishedlink_dict = {stepname: unfinished_data}
            link_dict.update(unfinishedlink_dict)

            try:
                verifylib.verify_item_rules(
                    stepname, "materials", step.expected_materials, link_dict
                )
            except FormatError as e:
                t = traceback._format_final_exc_line(type(e), e)
                exit(t)

            except RuleVerificationError as e:
                t = traceback._format_final_exc_line(type(e), e)
                exit(t)

            print("step_verify.materials検証OK")


def verify_step_products(stepname, layout, link_dir_path):
    """
    6.12 nosho
    Stepで作成したLink metadataに対して、
    Layout file通りにproductsが作成されたかを確認する

    <Arguments>
    stepname: 実行したStep名
    layout: Layout file（Layout型)
    link_dir_path: link metadataのディレクトリパス

    return:

    <Exceptions>
        SignatureVerificationError
        ExecutingDiffCommandError
        FormatError
        RuleVerificationError

    """

    for step in layout.steps:
        if step.name == stepname:
            # 6.24追記　nosho productsの記載がない場合に検証スキップする
            if step.expected_products:

                keyid = str(step.pubkeys[0])
                filename = in_toto.models.link.FILENAME_FORMAT.format(
                    step_name=step.name, keyid=keyid
                )
                filepath = os.path.join(link_dir_path, filename)

                try:
                    metadata = Metadata.load(filepath)
                    finished_link = metadata.get_payload()
                except IOError as e:
                    exit("指定したLink metadataが存在しません", e)

                # 6.13 nosho 追記：Link metadataの署名検証
                authorized_key = layout.keys.get(keyid)
                try:
                    metadata.verify_signature(authorized_key)
                    print(step.name, "Link metadataの署名検証OK")

                except SignatureVerificationError as e:
                    exit("署名検証エラー", filepath, e)

                except KeyExpirationError as e:     # gpg用エラーいらん
                    exit("Skipping link. %s", e)
            else:
                exit("productsに記載がないためproducts検証終了")

            # command検証
            expected_command = step.expected_command
            command = finished_link.command
            try:
                verify_command(command, expected_command)
            except ExecutingDiffCommandError as e:
                t = traceback._format_final_exc_line(type(e), e)
                exit(t)

            # アーティファクトルール検証
            fn_link_dict = {}
            fn_link_dict[step.name] = finished_link
            # { <step名> : <link dictオブジェクト> }の形
            try:
                verifylib.verify_item_rules(
                    step.name, "products", step.expected_products, fn_link_dict
                )
            except FormatError as e:
                t = traceback._format_final_exc_line(type(e), e)
                exit(t)

            except RuleVerificationError as e:
                t = traceback._format_final_exc_line(type(e), e)
                exit(t)

            print("step_verify.products検証OK")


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

    if command == expected_command:
        print("commandの一致")

    else:
        raise ExecutingDiffCommandError(
            " Run command '{0}' differs from expected command '{1}'".format(
                command, expected_command
            )
        )


class ExecutingDiffCommandError(Error):
    """Error when executing different commands"""


class MaterialsVerificationError(Error):
    """Stepのmaterials検証でのエラー"""


class ProductsVerificationError(Error):
    """Stepのproducts検証でのエラー"""


class EndOfStep(Error):
    """Stepの処理を実行しないエラー"""


class StepNotFoundError(Error):
    """指定したStepがLayout file上に存在しないエラー"""
