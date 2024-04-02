from securesystemslib import interface
from securesystemslib.signer import SSlibSigner
from in_toto.models.layout import Layout
from in_toto.models.metadata import Envelope

def main():
  # Load Alice's private key to later sign the layout
  key_owner = interface.import_rsa_privatekey_from_file("owner")
  signer_owner = SSlibSigner(key_owner)
  # Fetch and load Bob's and Carl's public keys
  # to specify that they are authorized to perform certain step in the layout
  key_funcA = interface.import_rsa_publickey_from_file("../functionaryA/funcA.pub")
  key_funcB = interface.import_rsa_publickey_from_file("../functionaryB/funcB.pub")
  key_funcC = interface.import_rsa_publickey_from_file("../functionaryC/funcC.pub")
  key_funcZ = interface.import_rsa_publickey_from_file("../keys/funcZ.pub")

  layout = Layout.read({
      "_type": "layout",
      "keys": {
          key_funcA["keyid"]: key_funcA,
          key_funcB["keyid"]: key_funcB,
          key_funcC["keyid"]: key_funcC,
          key_funcZ["keyid"]: key_funcZ,

      },
      "steps": [{
          "name": "modify_code",
          "expected_materials": [["MATCH", "src/update.c", "WITH", "PRODUCTS",
                                "FROM", "write_code"], ["DISALLOW", "*"]],
          "expected_products": [["MODIFY", "src/update.c"], ["DISALLOW", "*"]],
          "pubkeys": [key_funcA["keyid"], key_funcZ["keyid"]],
          "expected_command": [
              "bash"
          ],
          "threshold": 1,
        },{
          "name": "build",
          "expected_materials": [["MATCH", "src/update.c", "WITH", "PRODUCTS",
                                "FROM", "modify_code"], ["DISALLOW", "*"]],
          "expected_products": [["CREATE", "bin/update.out"], ["DISALLOW", "*"]],
          "pubkeys": [key_funcB["keyid"]],
          "expected_command": [
            "make"
          ],
          "threshold": 1,
        },{
          "name": "package",
          "expected_materials": [["MATCH", "bin/update.out", "WITH", "PRODUCTS", "FROM",
                                "build"], ["DISALLOW", "*"]],
          "expected_products": [["CREATE", "bin/update.tar.gz"], ["DISALLOW", "*"]],
          "pubkeys": [key_funcC["keyid"]],
          "expected_command": [
              "tar",
              "-zcvf",
              "update.tar.gz",
              "update.out",
              "../oss_lib/hello/libhello.so",
              "update.out"
          ],
          "threshold": 1,
        }],
      "inspect": [{
          "name": "untar",
          "expected_materials": [
              ["MATCH", "bin/update.tar.gz", "WITH", "PRODUCTS", "FROM", "package"],
              # FIXME: If the routine running inspections would gather the
              # materials/products to record from the rules we wouldn't have to
              # ALLOW other files that we aren't interested in.
              #["ALLOW", ".keep"],
              ["ALLOW", "owner.pub"],
              ["ALLOW", "root.layout"],
              ["ALLOW", "*.link"],
              ["DISALLOW", "*"]
          ],
          "expected_products": [
              ["MATCH", "bin/update.out", "WITH", "PRODUCTS", "FROM", "build"],
              # FIXME: See expected_materials above
              #["ALLOW", "demo-project/.git/*"],
              ["ALLOW", "update.tar.gz"],
              #["ALLOW", ".keep"],
              ["ALLOW", "owner.pub"],
              ["ALLOW", "root.layout"],
              ["ALLOW", "*.link"],
              ["DISALLOW", "*"]
          ],
          "run": [
              "tar",
              "-xvzf",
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
