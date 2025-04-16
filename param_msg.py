import sys

# 2025.03.06 nosho
# 正常メッセージ
STEP_ICON = ">>「"
START = "」開始"
END = "」完了"

START_MSG = ">>    "
LAYOUT_START = ">>    Laytout file検証開始"
LAYOUT_COMPLETED = ">>    Layout file検証完了"
VERIFY_MATERIALS_START = ">>    materials検証開始"
VERIFY_MATERIALS_COMPLETED = ">>    materials検証完了"
COMMAND_START = ">>    command実行開始"
COMMAND_COMPLETED = ">>    command実行完了"
VERIFY_PRODUCTS_START = ">>    products検証開始"
VERIFY_PRODUCTS_COMPLETED = ">>    products検証完了"
CREATE_LINK_START = ">>    Link metadata作成開始"
CREATE_LINK_COMPLETED = ">>    Link metadata作成完了"

# ERRORメッセージ
ERROR = ">>    ERROR⚠ "

ER_LAYOUT_SIG = ">>    ERROR⚠ Layout fileの署名検証が失敗"
ER_LAYOUT_DATE = ">>    ERROR⚠ Layout fileの有効期限検証が失敗"
ER_LINK_KEY = ">>    ERROR⚠ Link metadataの署名鍵を指定してください"
ER_LAYOUT_KEY = ">>    ERROR⚠ Layout fileの署名検証鍵を指定してください"
ER_EXCUTE_CMD = ">>    ERROR⚠ command実行時エラー"
ER_NO_LAYOUT = ">>    ERROR⚠ Layout fileを指定してください"
ER_LINK_SIG = "Link metadataの署名検証が失敗"

# ER_NO_STEP_NAME = ""
ER_SIGNER = ">>    ERROR⚠ signerオブジェクトを指定してください"
ER_STR = "には文字列を指定してください"
ER_LIST = "にはListを指定してください"
ER_MISMATCH_M = "Link metadataのmaterials "
ER_MISMATCH_P = "Link metadataのproducts "
ER_MISMATCH = "がLayout fileと一致しない"
ER_CMD1 = "commandが異なります"
ER_CMD2 = ">>            Layout file   :"
ER_CMD3 = ">>            Link metadata :"
ER_DIFF = "に関連するデータが異なります"

ER_RULE = "アーティファクトルール検証エラー"
ER_RULE_DISALLOW = ">>    ERROR⚠  disallow ルール検証エラー"
ER_RULE_REQUIRE = ">>    ERROR⚠  require ルール検証エラー"
ER_RULE_MSG = "未検証："

ER_MATERIALS = ">>    materialsに"
ER_PRODUCTS = ">>    productsに"
ER_YES = "が存在します"
ER_NO = "が存在しません"
ER_NO_STEP = ">>    ERROR⚠  Step "

ER_EXIST = "ルールが存在します"  # Warningに
ER_EXIST_CREATE = ">>    WARNING⚠  materialsに create ルールが存在します"
ER_EXIST_DELETE = ">>    WARNING⚠  materialsに delete ルールが存在します"
ER_EXIST_MODIFY = ">>    WARNING⚠  materialsに modify ルールが存在します" 
# ER_EXIST_REQUIRE = ">>    ERROR⚠  materialsに require ルールが存在します"
ER_EXIST_MATCH = ">>    WARNING⚠  productsに match ルールが存在します"

# Warning
WARN_0 = ">>    WARNING⚠  "
WARN_1 = ">>    WARNING⚠  パターン["
WARN_2 = ">>    WARNING⚠  materialsに"
WARN_3 = ">>    WARNING⚠  productsに"
WARN_4 = ">>    WARNING⚠  Step"

FAIL_RULE = "ルールが存在します"
WARN_FAIL = "]が不正です"
NO_EXIST = "]が存在しません"
EXIST = "]が存在します"
NO_EXIST_LINK = "]で指定されたLink metadataが存在しません"
DIFF_HASH = "]のハッシュが異なります"
NOT_CN = "]に変更がありません"

WAR_FAIL_MATCH = "match"
WAR_FAIL_CREATE = "create"
WAR_FAIL_DELETE = "delete"
WAR_FAIL_MODIFY = "modify"


def usage():
    """ コマンドの使い方を表示 """
    # print("Usage: python script.py <arg1> <arg2> [--option1 value] [--option2 value] ...")
    print("\nUsage(Step): python3 functionary.py step_name layout_path --veri..., --signing...<Option>")
    print(">>  Step説明文")
    print("Usage(Inspection): python3 functionary.py step_name layout_path -inspect <Option>")
    print(">>  Inspect説明文")

    print("\nArguments:")
    print("  step_name:  実行したいStep名を指定")
    print("  layout_path:  Layout fileパスを指定")
    print("\nOptions:")
    print("  -k, --layout-gpg-keyid:  Layout fileの署名検証用GPG鍵ID")
    print("  -g, --layout-gpg-home:  Layout fileの署名検証用GPG鍵のディレクトリパス")
    print("  -v, --verification-keys:  Layout fileの署名検証用の鍵")
    print("  -l, --link-dir:  Layout fileの格納先パス（デフォルト: 現在のディレクトリ）")
    print("  -r, --record-streams:  標準入力・標準出力を記録する（デフォルト: True）")
    print("  -G, --gpg:  結果のリンクメタデータに署名するためのGPG鍵ID")
    print("  -H, --gpg-home:  結果のリンクメタデータに署名するためのGPG鍵のディレクトリパス")
    print("  -s, --signing-key: 結果のLink metadataの署名鍵のパス")
    print("  -e, --exclude-patterns:  Link metadataに記録される特定のファイルを除外するファイルのパターン")
    print("  -b, --base-path:  アーティファクトを記録する相対パス")
    print("  -c, --compact-json:  メタデータを最もコンパクトな JSON 表現で記述する")
    print("  -E, --record-environment:  環境情報を記録する")
    print("  -n, --normalize-line-endings:  改行コードを統一する")
    print("  -Ls, --lstrip_paths:  アーティファクトのパスの左側を削除するために使用するパス")
    print("  -mdir, --metadata_directory:  結果のLink metadataの格納先パス")
    print("  -dsse, --use_dsse:  メタデータの生成に DSSE を使用する")
    print("  -time, --timeout:  結果のLink metadataの格納先パス")
    print("  -p, --password:  使用する鍵のパスワード（必要な場合のみ）")
    print("  -i, --inspect:  inspectを実行する")

    print("\nExample:")
    print("  python functionary.py step_name layout_path --verification-keys owner.pub --signing-key code")


