"""
Layout fileのStep(正常系のテスト用)
（すべてのアーティファクトルールの検証が実行されるかのテスト）
1. ex_code, import, makefile (既存のもの)
2. code
3. build
4. package

"""
# 2024.11.06 in-totov3.0.0に合わせて変更
# from securesystemslib import interface
# from securesystemslib.signer import SSlibSigner
from cryptography.hazmat.primitives.serialization import load_pem_private_key
from securesystemslib.signer import CryptoSigner
from in_toto.models.layout import Layout
from in_toto.models.metadata import Envelope
# https://github.com/in-toto/in-toto/issues/663
from in_toto.models._signer import load_public_key_from_file


def main():
    # Load Alice's private key to later sign the layout
    # 2024.11.06 in-totov3.0.0に合わせて変更
    with open("ecu01", "rb") as f:
        key_owner = load_pem_private_key(f.read(), None)
    # key_owner = interface.import_rsa_privatekey_from_file("ecu01")
    signer_owner = CryptoSigner(key_owner)

    # Fetch and load Bob's and Carl's public keys
    # to specify that they are authorized to perform certain step in the layout
    # 2024.11.06 in-totov3.0.0に合わせて変更
    # key_code = interface.import_rsa_publickey_from_file(
    key_code = load_public_key_from_file(
        "../functionary_code/code.pub")
    # key_build = interface.import_rsa_publickey_from_file(
    key_build = load_public_key_from_file(
        "../functionary_build/build.pub")
    # key_package = interface.import_rsa_publickey_from_file(
    key_package = load_public_key_from_file(
        "../functionary_package/package.pub")
    # key_funcZ = interface.import_rsa_publickey_from_file(
    #     "../functionary_import/funcZ.pub")
    # key_import = interface.import_rsa_publickey_from_file(
    key_import = load_public_key_from_file(
        "../functionary_import/import.pub")

    layout = Layout.read({
        "_type": "layout",
        "keys": {
            key_code["keyid"]: key_code,
            key_build["keyid"]: key_build,
            key_package["keyid"]: key_package,
            # key_funcZ["keyid"]: key_funcZ,
            key_import["keyid"]: key_import,
        },
        "steps": [
            {
                "name": "import",
                "expected_materials": [],
                "expected_products": [],
                "pubkeys": [key_import["keyid"]],
                "expected_command": [],
                "threshold": 1,
            }, {
                "name": "ex_code",
                "expected_materials": [],
                "expected_products": [],
                "pubkeys": [key_code["keyid"]],
                "expected_command": [],
                "threshold": 1,
            }, {
                "name": "makefile",
                "expected_materials": [],
                "expected_products": [],
                "pubkeys": [key_build["keyid"]],
                "expected_command": [],
                "threshold": 1,
            }, {
                "name": "test",
                "expected_materials": [],
                "expected_products": [],
                "pubkeys": [key_build["keyid"]],
                "expected_command": [],
                "threshold": 1,
            }, {
                "name": "code",
                "expected_materials": [
                    ["MATCH", "src/update.c", "WITH", "PRODUCTS",
                     "FROM", "ex_code"],
                    # ["DELETE", "src/delete.txt"],
                    ["DISALLOW", "*"]
                    ],
                "expected_products": [
                    ["MODIFY", "src/update.c"],
                    ["DISALLOW", "*"]
                    ],
                "pubkeys": [key_code["keyid"]],
                "expected_command": [
                    "bash",
                    "src/updatescript.sh"
                ],
                "threshold": 1,
            }, {
                "name": "build",
                "expected_materials": [
                    ["MATCH", "src/update.c", "WITH", "PRODUCTS",
                     "FROM", "test"],
                    # ["MATCH", "oss_lib/version/version.o",
                    #  "WITH", "PRODUCTS", "FROM", "import"],
                    # ["MATCH", "makefiles", "WITH", "PRODUCTS",
                    #  "FROM", "import"],
                    # 2025.02.19 nosho リファクタリング時の仕様追加により、
                    # 　materialsに記載できるルールを変更したためコメントアウト
                    # ["ALLOW", "makefile"],
                    ["DISALLOW", "*"]
                    ],
                "expected_products": [
                    ["REQUIRE", "bin/update.out"],
                    # ["DISALLOW", "*"]
                    ],
                "pubkeys": [key_build["keyid"]],
                "expected_command": [
                    "make"
                ],
                "threshold": 1,
            }, {
                "name": "package",
                "expected_materials": [
                    ["MATCH", "bin/update.out", "WITH", "PRODUCTS",
                     "FROM", "build"],
                    ["MATCH", "oss_lib/hello/libhello.so", "WITH", "PRODUCTS",
                     "FROM", "import"],
                    ["DISALLOW", "*"]
                    ],
                "expected_products": [
                    ["REQUIRE", "update.tar.gz"],
                    # ["DISALLOW", "*"]
                    ],
                "pubkeys": [key_package["keyid"]],
                "expected_command": [
                    "tar",
                    "-cvzf",
                    "update.tar.gz",
                    "bin/update.out",
                    "oss_lib/hello/libhello.so"
                ],
                "threshold": 1,
            }],
        "inspect": [{
            "name": "untar",
            "expected_materials": [
                ["MATCH", "update.tar.gz", "WITH", "PRODUCTS",
                 "FROM", "package"],
                # 2025.02.19 nosho リファクタリング時の仕様追加により、
                # 　materialsに記載できるルールを変更したためコメントアウト
                # ["ALLOW", "ecu01.pub"],
                # ["ALLOW", "root.layout"],
                ["DISALLOW", "*"]
            ],
            "expected_products": [
                # MATCH指定したアーティファクトをAllowで再度指定していたためエラー出力されず
                ["MATCH", "bin/update.out", "WITH", "PRODUCTS",
                 "FROM", "build"],
                # ["MATCH", "oss_lib/hello/libhello.so", "WITH", "PRODUCTS",
                #  "FROM", "import"],
                # ["ALLOW", "bin/update.out"],
                # ["ALLOW", "oss_lib/hello/libhello.so"],
                ["ALLOW", "ecu01.pub"],
                ["ALLOW", "root.layout"],
                ["ALLOW", "update.tar.gz"],
                ["DISALLOW", "*"]
            ],
            "run": [
                "tar",
                "-xzvf",
                "update.tar.gz",
            ]
            }],
    })

    metadata = Envelope.from_signable(layout)

    # Sign and dump layout to "root.layout"
    metadata.create_signature(signer_owner)
    metadata.dump("root.layout")
    print('Created demo in-toto layout as "root.layout".')


if __name__ == '__main__':
    main()
