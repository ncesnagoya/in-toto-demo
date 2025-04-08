"""
Layout fileのStep(正常系のテスト用)
（すべてのアーティファクトルールの検証が実行されるかのテスト）
1. ex_code, import, makefile (既存のもの)
2. code
3. build
4. package

Link metadata
create-code:
in-toto-run -n create-code --signing-key functionary_code/code -p develop_repository/src/update.c -d develop_repository/link_metadata --use-dsse -- bash develop_repository/src/updatescript.sh
pack:
in-toto-run -n pack --signing-key functionary_package/package -m develop_repository/src/update.c -p develop_repository/pack.tar.gz -d develop_repository/link_metadata --use-dsse -- tar -cvzf develop_repository/pack.tar.gz develop_repository/src/update.c

"""
# 2024.11.06 in-totov3.0.0に合わせて変更
from cryptography.hazmat.primitives.serialization import load_pem_private_key
from securesystemslib.signer import CryptoSigner
from in_toto.models.layout import Layout
from in_toto.models.metadata import Envelope
from in_toto.models._signer import load_public_key_from_file


def main():
    # 2024.11.06 in-totov3.0.0に合わせて変更
    with open("/home/vagrant/demo2/owner_ecu01/ecu01", "rb") as f:
        key_owner = load_pem_private_key(f.read(), None)
    signer_owner = CryptoSigner(key_owner)

    # 2024.11.06 in-totov3.0.0に合わせて変更
    key_code = load_public_key_from_file(
        "/home/vagrant/demo2/functionary_code/code.pub")
    key_package = load_public_key_from_file(
        "/home/vagrant/demo2/functionary_package/package.pub")

    layout = Layout.read({
        "_type": "layout",
        "keys": {
            key_code["keyid"]: key_code,
            key_package["keyid"]: key_package,
        },
        "steps": [
            {
                "name": "create-code",
                "expected_materials": [
                    ["DISALLOW", "*"]
                    ],
                "expected_products": [
                    ["CREATE", "develop_repository/src/update.c"],
                    ["DISALLOW", "*"]
                    ],
                "pubkeys": [key_code["keyid"]],
                "expected_command": [
                    "bash",
                    "develop_repository/src/updatescript.sh"
                ],
                "threshold": 1,
            }, {
                "name": "pack",
                "expected_materials": [
                    ["MATCH", "develop_repository/src/update.c", "WITH", "PRODUCTS",
                     "FROM", "create-code"],
                    ["DISALLOW", "*"]
                    ],
                "expected_products": [
                    ["CREATE", "develop_repository/pack.tar.gz"],
                    ["DISALLOW", "*"]
                    ],
                "pubkeys": [key_package["keyid"]],
                "expected_command": [
                    "tar",
                    "-cvzf",
                    "develop_repository/pack.tar.gz",
                    "develop_repository/src/update.c",
                ],
                "threshold": 1,
            }],
        "inspect": [{
            "name": "unpack",
            "expected_materials": [
                ["ALLOW", "develop_repository/pack.tar.gz"],
                ["DISALLOW", "*"]
            ],
            "expected_products": [
                ["ALLOW", "develop_repository/src/update.c"],
                ["ALLOW", "develop_repository/pack.tar.gz"],
                ["DISALLOW", "*"]
            ],
            "run": [
                "tar",
                "-xzvf",
                "develop_repository/pack.tar.gz",
            ]
            }],
    })

    metadata = Envelope.from_signable(layout)

    # Sign and dump layout to "root.layout"
    metadata.create_signature(signer_owner)
    metadata.dump("simple.layout")
    print('Created demo in-toto layout as "simple.layout".')


if __name__ == '__main__':
    main()
