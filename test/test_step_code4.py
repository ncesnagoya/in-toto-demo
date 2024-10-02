"""
step_code4.pyのテスト
実行ディレクトリ demo2/develop
実行コマンド ../test/test_step_code4.py

"""

import os
import unittest
from step_code4 import step_code
from securesystemslib.signer import SSlibSigner
from securesystemslib import interface
from in_toto.models.metadata import Envelope
from in_toto.models.layout import (
    SUBLAYOUT_LINK_DIR_FORMAT,
    Inspection,
    Layout,
    Step,
) 

class TestStepCode4(unittest.TestCase):
  def TestLayout(self):

    key_owner = interface.import_rsa_privatekey_from_file("../project_owner/owner")
    signer_owner = SSlibSigner(key_owner)

    key_funcA = interface.import_rsa_publickey_from_file("../functionaryA/funcA.pub")
    key_funcB = interface.import_rsa_publickey_from_file("../functionaryB/funcB.pub")

    # Create layout with one inspection
    self.layout = Layout.read({
        "_type" : "layout",
        "expires" : "2024-06-29T17:34:23Z",
        "keys" : {
          key_funcA["keyid"]: key_funcA,
          key_funcB["keyid"]: key_funcB,
        },
        "steps" : [
          { 
            "_type": "step",
            "name": "code",
            "threshold": 1,
            "expected_materials": [],
            "expected_products": [
              ["CREATE", "foo.py"]
            ],
            "pubkeys": [
              key_funcA["keyid"]
            ],
            "expected_command": ["vi"]
          },
          { 
            "_type": "step",
            "name": "package-test",
            "threshold": 1,
            "expected_materials": [
              ["MATCH", "foo.py", "WITH", "PRODUCTS", "FROM", "code"]
            ],
            "expected_products": [
              ["CREATE", "foo.tar.gz"]
            ],
            "pubkeys": [
              key_funcB["keyid"]
            ],
            "expected_command": ["tar", "zcvf", "foo.tar.gz", "foo.py"]
          }
        ],
        "inspect": [],
      }
    )

    metadata = Envelope.from_signable(self.layout)

    # Sign and dump layout to "root.layout"
    metadata.create_signature(signer_owner)
    metadata.dump("../project_owner/root.layout")
    print('Created demo in-toto layout as "root.layout".')



# no_materials = TestStepCode4()
# no_materials.TestLayout()
# step_code()