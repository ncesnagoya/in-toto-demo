# from securesystemslib.signer import CryptoSigner
from in_toto.models._signer import GPGSigner
import subprocess
import shlex

from in_toto.models.layout import Layout, Step, Inspection
from in_toto.models.metadata import Metablock
"""
目的 : Layout fileをgpg鍵で署名する

keyid = "E99443CD471EC4E6522C3BE4A5D47135808F386E"
homedir = "/home/vagrant/.gnupg"
signer = GPGSigner(keyid=keyid, homedir=homedir)

Lyaout file or link metadataに署名するコマンド例
in-toto-sign -f root_gpg.layout --gpg E99443CD471EC4E6522C3BE4A5D47135808F386E --gpg-home /home/vagrant/.gnupg

"""
"""
gpg key
{'e99443cd471ec4e6522c3be4a5d47135808f386e': {'method': 'pgp+rsa-pkcsv1.5', 'type': 'rsa', 'hashes': ['pgp+SHA2'], 'creation_time': 1742366897, 'keyid': 'e99443cd471ec4e6522c3be4a5d47135808f386e', 'keyval': {'private': '', 'public': {'e': '010001', 'n': 'c528ca1b32241bb8557d08b775ef30d2007fe28c7230c7eebc97f8e46d7d6545d2fb4e40b97744ebbc8010863bef03857a12278308b7e5698e2664867aea7a89d4c77191661ba0c9b94a5480f64bf4880bb40a9045b5d50aa33b19ba83900c8b509747c114faca77f8c4545485b071bc21cf0afcb680d0b602d0378d17c900179e38f2a8079cb3813a475b338c8befd9276484665274230d9cbb1cfd9829ba78f919d6ea65cf5bf35660041d91d62684c038883b30c920f2f4c4411f2c58f5a9ccc99e065d4ea5b268f88ad828f6840922c9461c6fe0acc945e50f647112d4f449e8d2b25657c73d4baaec54f7a3c2a09b2d54530eb9917aed724f64652939c3'}}, 'subkeys': {'27bc767e4f275eaf2935b03133da9a3f444a3389': {'method': 'pgp+rsa-pkcsv1.5', 'type': 'rsa', 'hashes': ['pgp+SHA2'], 'creation_time': 1742366897, 'keyid': '27bc767e4f275eaf2935b03133da9a3f444a3389', 'keyval': {'private': '', 'public': {'e': '010001', 'n': 'aec4ac4ae8774d93a2749a0a0c07010ff27fb2c8c387c7b8a4cfc5ed6869186a002294ac3ea14926e6956de23408b6a170882f665d42be8fce291cfc079b030264bc6c14be36dcd0320d995901c990989461b4cbd28177342f17e15bf95b70e6cb29ea763e9f981a802d89a9c5df3c6d67c89a84c813be8c8f9eefd3f05d53906fe1c6d95e2a479986e537f8f5dda506bdc3dbca32dfbaa303c70a5a1198142a87679fad4dc6bddec147195fa2516c90db6661be8cbb8c2f5e638deb11adba2fd71dbf0c8704488291f42aa1b50c8d2d89a84d64f58ac08c8209c820841a96e107470c8c96ab87e2ef0a92abc4d5bf3bae8a13098a90136d3d904879735eaa7b'}}}}}}

"""
# Create an empty layout
# layout = Layout()

# Set expiration date so that the layout will expire in 4 months from now.


def main():
    layout = Layout.read({
        "_type": "layout",
        "keys": {},  # keys をリストではなく辞書型で設定
        "steps": [
            {
                "name": "test_gpg",
                "expected_materials": [["DISALLOW", "*"]],
                "expected_products": [
                    ["CREATE", "develop_repository/bin/update.out"],
                    ["DISALLOW", "*"]
                ],
                "pubkeys": [],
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
                "pubkeys": [],
                "expected_command": [
                    "bash",
                    "src/updatescript.sh"
                ],
                "threshold": 1,
            }],
        "inspect": [{
            "name": "",
            "expected_materials": [],
            "expected_products": [],
            "run": []
        }],
    })

    layout.set_relative_expiration(months=4)

    metablock = Metablock(signed=layout)
    # metablock.create_signature(signer)
    metablock.dump("root_gpg.layout")


if __name__ == '__main__':
    main()

    print("\n◎  in-toto-sign")
    sign_cmd = ("in-toto-sign"
                " -f root_gpg.layout"
                " --gpg E99443CD471EC4E6522C3BE4A5D47135808F386E"
                " --gpg-home /home/vagrant/.gnupg")
    print(sign_cmd, "\n")
    subprocess.run(shlex.split(sign_cmd),
                   check=True, capture_output=False, text=True)
