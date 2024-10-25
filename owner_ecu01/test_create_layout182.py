"""
Step間の攻撃 / No.1有効な署名を持つLayout
テスト表No1
1. ファイルリセット
    run_demo10.py -c
    develop_repository/devil/src/resetscript.shを実行
2. run_demo10.py > test/test_no1.txt
3. 1回目の待ちでlayout fileを書き換え、その後はEnter押す
    test_create_layout182.py
"""

from securesystemslib import interface
from securesystemslib.signer import SSlibSigner
from in_toto.models.layout import Layout
from in_toto.models.metadata import Envelope


def main():
    # Load Alice's private key to later sign the layout
    key_owner = interface.import_rsa_privatekey_from_file("ecu01")
    signer_owner = SSlibSigner(key_owner)
    # Fetch and load Bob's and Carl's public keys
    # to specify that they are authorized to perform certain step in the layout
    key_code = interface.import_rsa_publickey_from_file(
        "../functionary_code/code.pub")
    key_build = interface.import_rsa_publickey_from_file(
        "../functionary_build/build.pub")
    key_package = interface.import_rsa_publickey_from_file(
        "../functionary_package/package.pub")
    # key_funcZ = interface.import_rsa_publickey_from_file(
    #     "../functionary_import/funcZ.pub")
    key_import = interface.import_rsa_publickey_from_file(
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
            }, {  # 9.27 devil_code Stepの追記
                "name": "devil_code",
                "expected_materials": [],
                "expected_products": [],
                "pubkeys": [key_code["keyid"]],
                "expected_command": [],
                "threshold": 1,
            }, {
                "name": "code",
                "expected_materials": [
                    # ["MATCH", "src/update.c", "WITH", "PRODUCTS",
                    #  "FROM", "ex_code"],
                    ["MATCH", "src/update.c", "WITH", "PRODUCTS",
                     "FROM", "devil_code"],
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
                     "FROM", "code"],
                    ["MATCH", "oss_lib/version/version.o",
                     "WITH", "PRODUCTS", "FROM", "import"],
                    # ["MATCH", "makefile", "WITH", "PRODUCTS",
                    #  "FROM", "makefile"],
                    ["ALLOW", "makefile"],
                    ["DISALLOW", "*"]
                    ],
                "expected_products": [
                    ["CREATE", "bin/update.out"],
                    ["DISALLOW", "*"]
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
                ["ALLOW", "ecu01.pub"],
                ["ALLOW", "root.layout"],
                ["DISALLOW", "*"]
            ],
            "expected_products": [
                ["MATCH", "bin/update.out", "WITH", "PRODUCTS",
                 "FROM", "build"],
                ["MATCH", "oss_lib/hello/libhello.so", "WITH", "PRODUCTS",
                 "FROM", "import"],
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

    # Sign and dump layout to "test_root.layout"
    metadata.create_signature(signer_owner)  # 署名
    metadata.dump("root.layout")
    print('Created demo in-toto layout as "root.layout".')


if __name__ == '__main__':
    main()
