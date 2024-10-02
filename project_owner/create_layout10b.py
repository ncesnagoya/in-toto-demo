"""
2024.9.19
layout.read()の中身をjsonファイルにする際、
keys: {}の部分を作成するメソッドと処理を追記したもの

"""
from securesystemslib import interface
from securesystemslib.signer import SSlibSigner
from in_toto.models.layout import Layout
from in_toto.models.metadata import Envelope


def conv_key_value(json_data_key):
    key = {json_data_key["keyid"]: json_data_key}
    return key


def main():
    # Load Alice's private key to later sign the layout
    key_owner = interface.import_rsa_privatekey_from_file("owner")
    signer_owner = SSlibSigner(key_owner)
    # Fetch and load Bob's and Carl's public keys
    # to specify that they are authorized to perform certain step in the layout
    key_funcA = interface.import_rsa_publickey_from_file(
        "../functionaryA/funcA.pub")
    key_funcB = interface.import_rsa_publickey_from_file(
        "../functionaryB/funcB.pub")
    key_funcC = interface.import_rsa_publickey_from_file(
        "../functionaryC/funcC.pub")
    # key_funcZ = interface.import_rsa_publickey_from_file("../keys/funcZ.pub")
    key_funcS = interface.import_rsa_publickey_from_file("../keys/funcS.pub")

    import_keys = {
        "key_funcA": key_funcA,
        "key_funcB": key_funcB,
        "key_funcC": key_funcC,
        "key_funcS": key_funcS
        }
    results = {}
    for key, data in import_keys.items():
        result = conv_key_value(data)
        results.update(result)
    keydata = dict(keys=results)
    print(keydata)
    # print("value", value)

    layout = Layout.read({
        "_type": "layout",
        "keys": {
            key_funcA["keyid"]: key_funcA,
            key_funcB["keyid"]: key_funcB,
            key_funcC["keyid"]: key_funcC,
            # key_funcZ["keyid"]: key_funcZ,
            key_funcS["keyid"]: key_funcS,
        },
        "steps": [
            {
                "name": "import",
                "expected_materials": [],
                "expected_products": [],
                "pubkeys": [key_funcS["keyid"]],
                "expected_command": [],
                "threshold": 1,
            }, {
                "name": "ex_code",
                "expected_materials": [],
                "expected_products": [],
                "pubkeys": [key_funcA["keyid"]],
                "expected_command": [],
                "threshold": 1,
            }, {
                "name": "makefile",
                "expected_materials": [],
                "expected_products": [],
                "pubkeys": [key_funcB["keyid"]],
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
                "pubkeys": [key_funcA["keyid"]],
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
                "pubkeys": [key_funcB["keyid"]],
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
                "pubkeys": [key_funcC["keyid"]],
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
                ["ALLOW", "owner.pub"],
                ["ALLOW", "root.layout"],
                ["DISALLOW", "*"]
            ],
            "expected_products": [
                ["MATCH", "bin/update.out", "WITH", "PRODUCTS",
                 "FROM", "build"],
                ["MATCH", "oss_lib/hello/libhello.so", "WITH", "PRODUCTS",
                 "FROM", "import"],
                ["ALLOW", "owner.pub"],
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
