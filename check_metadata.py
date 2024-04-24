from in_toto.models.metadata import Metadata, Envelope
from shutil import copyfile, copytree, rmtree
import os

#ディレクトリコピー、削除テスト
# copytree("develop/link_metadata", "develop/final_product/link_metadata")
# copyfile("develop/bin/update.out", "develop/final_product/update.out")
# dir_to_delete = "develop/final_product/link_metadata" 
# rmtree(dir_to_delete)
# os.remove("develop/final_product/update.out")


# layout = Metadata.load("project_owner/root.layout")
# # layout = Metadata.load("develop/final_product/test_root.layout")
# print(layout.payload)

# write_code = Metadata.load("develop/link_metadata/write_code.885940df.link")
# print(write_code.payload)
# print(write_code.signatures[0].keyid)
# codeZ = Metadata.load("develop/link_metadata/code.885940df.link")
# print(codeZ.payload)
codeA = Metadata.load("develop/link_metadata/code.776a00e2.link")
print(codeA.payload)

# version = Metadata.load("develop/link_metadata/scan.c4249e1f.link")
# print(version.payload)
# print(version.signatures[0].keyid)
# print(len(version.signatures))
# print(version.signatures[0].signature)

# makefile = Metadata.load("develop/link_metadata/makefile.885940df.link")
# print(makefile.payload)
# print(makefile.signatures[0].keyid)

# modify_code = Metadata.load("develop/final_product/link_metadata/modify_code.776a00e2.link")
# print(modify_code.payload)
# step_code = Metadata.load("develop/final_product/link_metadata/code.776a00e2.link")
# print(step_code.payload)

# build = Metadata.load("develop/link_metadata/build.2f89b927.link")
# print(build.payload)
# # print(build.signatures)

# package = Metadata.load("develop/final_product/link_metadata/package.d2c05b6e.link")
# print(package.payload)

# untar = Metadata.load("develop/final_product/untar.link")
# print(untar)

#コマンド
# in-toto-record start --step-name modify_code --use-dsse --key ../functionaryA/funcA --materials src/update.c
# vagrant@vagrant:~/demo2/develop$ bash src/updatescript.sh
# Replacement complete. Check update.c for changes.
# vagrant@vagrant:~/demo2/develop$ in-toto-record stop --step-name modify_code --use-dsse --products src/update.c --ke
# y ../functionaryA/funcA --metadata-directory link_metadata
# vagrant@vagrant:~/demo2/develop$ in-toto-run --step-name build --use-dsse --materials src/update.c oss_lib/version/version.o makefile --products bin/update.out --key ../functionaryB/funcB --metadata-directory link_metadata/ -- make
# vagrant@vagrant:~/demo2/develop$ in-toto-run --step-name package --use-dsse --materials bin/update.out --products bi
# n/update.tar.gz --key ../functionaryC/funcC --metadata-directory link_metadata/ -- tar -cvzf bin/update.tar.gz bin/update.out oss_lib/hello/libhello.so