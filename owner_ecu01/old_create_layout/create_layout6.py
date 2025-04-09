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
  key_code = interface.import_rsa_publickey_from_file("../functionary_code/code.pub")
  key_build = interface.import_rsa_publickey_from_file("../functionary_build/build.pub")
  key_package = interface.import_rsa_publickey_from_file("../functionary_package/package.pub")
  key_funcZ = interface.import_rsa_publickey_from_file("../functionary_import/funcZ.pub")
  key_import = interface.import_rsa_publickey_from_file("../functionary_import/import.pub")

  layout = Layout.read({
      "_type": "layout",
      "keys": {
          key_code["keyid"]: key_code,
          key_build["keyid"]: key_build,
          key_package["keyid"]: key_package,
          key_funcZ["keyid"]: key_funcZ,
          key_import["keyid"]: key_import,
      },
      "steps": [{
          "name": "scan",
          "expected_materials": [
            ["REQUIRE", "oss_lib/version/version.o"],
            ["REQUIRE", "oss_lib/hello/libhello.so"],
            #["DISALLOW", "*"] #不要なファイルがないことをチェック
            ],
          "expected_products": [
            ["REQUIRE", "oss_lib/version/version.o"], #insert version #外部ファイルが必ずある必要があるためREQUIRE
            ["REQUIRE", "oss_lib/hello/libhello.so"], #insert libhello #外部ファイルが必ずある必要があるためREQUIRE
            # ["DISALLOW", "*"]
            ],
          "pubkeys": [key_import["keyid"]],
          "expected_command": [],
          "threshold": 1,
        # },{
        #   "name": "write_code",
        #   "expected_materials": [
        #     ["DISALLOW", "*"]
        #     ],
        #   "expected_products": [
        #     ["CREATE", "src/update.c"], #insert update.c
        #     ["DISALLOW", "*"]
        #     ],
        #   "pubkeys": [key_funcZ["keyid"]],
        #   "expected_command": [],
        #   "threshold": 1,
        # },{
        #   "name": "makefile",
        #   "expected_materials": [
        #     ["DISALLOW", "*"]
        #     ],
        #   "expected_products": [
        #     ["CREATE", "makefile"], #insert
        #     ["DISALLOW", "*"]
        #     ],
        #   "pubkeys": [key_funcZ["keyid"]],
        #   "expected_command": [],
        #   "threshold": 1,
        },{
          "name": "code", #change
          "expected_materials": [
            ["REQUIRE", "src/update.c"], #change 変更前のファイルがあることがわかれば良い
            ],
          "expected_products": [
            ["MODIFY", "src/update.c"], #change materialsのsrc/update.cがmodifyされたかチェック
            ["DISALLOW", "*"] #変更したファイル以外に不要なものが作成されていないかチェック
            ],
          "pubkeys": [key_code["keyid"]],
          "expected_command": [
              "bash"
          ],
          "threshold": 1,
        },{
          "name": "build",
          "expected_materials": [
            ["MATCH", "src/update.c", "WITH", "PRODUCTS", "FROM", "code"], #change modify_code → code # buildで使用するファイルの正しさを記録
            ["MATCH", "oss_lib/version/version.o", "WITH", "PRODUCTS", "FROM", "scan"], # buildで使用するファイルの正しさを記録
            # ["MATCH", "makefile", "WITH", "PRODUCTS", "FROM", "makefile"], #change final product検証では不要
            ["DISALLOW", "*"] #buildしたいファイル以外の不要なファイルがないかチェック
            ],
          "expected_products": [
            ["REQUIRE", "bin/update.out"] #bin/update.outが必ず生成されている必要があるたREQUIRE
            # ["CREATE", "bin/update.out"], #buildによって作成されたファイルを記録
            # ["DISALLOW", "*"] #build実行後に不要なファイルがないかチェック
                                # CREATE + DISALLOWではなく、REQUIREのみでも良いか。
            ],
          "pubkeys": [key_build["keyid"]],
          "expected_command": [
            "make"
          ],
          "threshold": 1,
        },{
          "name": "package",
          "expected_materials": [
            ["MATCH", "bin/update.out", "WITH", "PRODUCTS", "FROM", "build"], # packageで使用するファイルの正しさを記録
            ["MATCH", "oss_lib/hello/libhello.so", "WITH", "PRODUCTS", "FROM", "scan"], # packageで使用するファイルの正しさを記録
            ["DISALLOW", "*"] #packageしたいファイル以外の不要なものがないかチェック
            ],
          "expected_products": [
            ["REQUIRE", "update.tar.gz"] #update.tar.gzが必ず生成されている必要があるたREQUIRE
            # ["CREATE", "update.tar.gz"], #記述方法の理由はbuild Step参照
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
              ["MATCH", "update.tar.gz", "WITH", "PRODUCTS", "FROM", "package"], #納品された成果物とそのLink metadataのハッシュ検証
              # FIXME: If the routine running inspections would gather the
              # materials/products to record from the rules we wouldn't have to
              # ALLOW other files that we aren't interested in.
              #["ALLOW", ".keep"],
              ["ALLOW", "ecu01.pub"], #あってもなくても良いためALLOW
              ["ALLOW", "root.layout"], #あってもなくても良いためALLOW
            #   ["ALLOW", "*.link"],
              ["DISALLOW", "*"] #不要なファイルがないかチェック
          ],
          "expected_products": [
              ["MATCH", "bin/update.out", "WITH", "PRODUCTS", "FROM", "build"], #納品された成果物とそのLink metadataのハッシュ検証
              ["MATCH", "oss_lib/hello/libhello.so", "WITH", "PRODUCTS", "FROM", "scan"], #納品された成果物とそのLink metadataのハッシュ検証
              # FIXME: See expected_materials above
              #["ALLOW", ".keep"],
              ["ALLOW", "ecu01.pub"],#あってもなくても良いためALLOW
              ["ALLOW", "root.layout"], #あってもなくても良いためALLOW
              #["ALLOW", ".git/*"],
              ["ALLOW", "update.tar.gz"], #untar.expected_materialsで一度チェックしているためREQUIREではなくALLOW
              # ["REQUIRE", "oss_lib/hello/libhello.so"], #MATCHで追加したため消去
              # ["ALLOW", "*.link"],
            #   ["ALLOW", "update.tar.gz"], #add
              ["DISALLOW", "*"] #不要なファイルがないかチェック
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
