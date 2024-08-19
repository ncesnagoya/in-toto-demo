"""
7.17 単体テスト
step_verify.py > chain_link_dict()
"""
import step_verify
import unittest
from in_toto.models.layout import Layout, Step
from securesystemslib.interface import (
    import_rsa_publickey_from_file,
)


class test_step_verify(unittest.TestCase):
    """
    test class of step_verify.py
    """
    @unittest.skip("skip test_chain_link_dict()")
    def test_chain_link_dict(self):
        """
        test method chain_link_dict()
        """
        # link_dir_pathの引数作成
        link_dir_path = "develop/link_metadata"

        # rule_listの引数作成
        rule_list = [{
            'rule_type': 'match', 'pattern': 'makefile',
            'source_prefix': '', 'dest_prefix': '', 'dest_type': 'products',
            'dest_name': 'makefileB'
        }]
        """
        [
            {'rule_type': 'match', 'pattern': 'src/update.c',
              'source_prefix': '', 'dest_prefix': '', 'dest_type': 'products',
              'dest_name': 'code'},
            {'rule_type': 'match', 'pattern': 'oss_lib/version/version.o',
              'source_prefix': '', 'dest_prefix': '', 'dest_type': 'products',
              'dest_name': 'import'},
            {'rule_type': 'match', 'pattern': 'makefile',
              'source_prefix': '', 'dest_prefix': '', 'dest_type': 'products',
              'dest_name': 'makefile'},
            {'rule_type': 'disallow', 'pattern': '*'}
        ]
        """

        # Layoutの引数作成
        key_funcA = import_rsa_publickey_from_file(
            "functionaryA/funcA.pub")
        key_funcB = import_rsa_publickey_from_file(
            "functionaryB/funcB.pub")
        key_funcC = import_rsa_publickey_from_file(
            "functionaryC/funcC.pub")
        key_funcS = import_rsa_publickey_from_file("keys/funcS.pub")

        step_name = "makefileB"
        expected_materials = []
        expected_command = []
        expected_products = [
            [
                "MATCH",
                "makefile",
                "WITH",
                "PRODUCTS",
                "FROM",
                step_name,
            ],
            ["DISALLOW", "*"],
        ]

        layout = Layout(
            keys={
                key_funcA["keyid"]: key_funcA,
                key_funcB["keyid"]: key_funcB,
                key_funcC["keyid"]: key_funcC,
                key_funcS["keyid"]: key_funcS,
                },
            steps=[
                Step(
                    name=step_name,
                    pubkeys=[key_funcB["keyid"]],
                    expected_materials=expected_materials,
                    expected_command=expected_command,
                    expected_products=expected_products
                )
            ],
        )

        step_verify.get_chain_link_dict(
            rule_list, layout, link_dir_path
        )

    def test_get_item_list(self):
        """
        test method get_item_list()
        """
        # rule_listの引数作成
        patternA = [{'rule_type': 'disallow', 'pattern': '*'}]
        patternB = [{'rule_type': 'create', 'pattern': 'bbb.c'}]
        patternC = [
            {'rule_type': 'match', 'pattern': 'aaa.c', 'source_prefix': '',
                'dest_prefix': '', 'dest_type': 'products', 'dest_name': 'code'},
            {'rule_type': 'create', 'pattern': 'bbb.c'},
            {'rule_type': 'delete', 'pattern': 'ccc.c'},
            {'rule_type': 'modify', 'pattern': 'ddd.c'},
            {'rule_type': 'allow', 'pattern': 'eee.c'},
            {'rule_type': 'require', 'pattern': 'fff.c'},
            {'rule_type': 'disallow', 'pattern': '*'}]
        patternD = [
            {'rule_type': 'match', 'pattern': 'aaa.c', 'source_prefix': '',
                'dest_prefix': '', 'dest_type': 'products', 'dest_name': 'code'},
            {'rule_type': 'create', 'pattern': 'bbb.c'},
            {'rule_type': 'delete', 'pattern': 'ccc.c'},
            {'rule_type': 'disallow', 'pattern': '*'},
            {'rule_type': 'modify', 'pattern': 'ddd.c'},
            {'rule_type': 'allow', 'pattern': 'eee.c'},
            {'rule_type': 'require', 'pattern': 'fff.c'}]
        patternE = [
            {'rule_type': 'match', 'pattern': 'aaa.c', 'source_prefix': '',
                'dest_prefix': '', 'dest_type': 'products', 'dest_name': 'code'},
            {'rule_type': 'create', 'pattern': 'bbb.c'},
            {'rule_type': 'delete', 'pattern': 'ccc.c'},
            {'rule_type': 'modify', 'pattern': 'ddd.c'},
            {'rule_type': 'allow', 'pattern': 'eee.c'},
            {'rule_type': 'require', 'pattern': 'fff.c'}]

        expectA = []
        expectB = ['bbb.c']
        expectC = ['aaa.c', 'bbb.c', 'ccc.c', 'ddd.c', 'eee.c', 'fff.c']
        expectD = ['aaa.c', 'bbb.c', 'ccc.c']
        expectE = ['aaa.c', 'bbb.c', 'ccc.c', 'ddd.c', 'eee.c', 'fff.c']

        rule_list = [patternA, patternB, patternC, patternD, patternE]
        expect_list = [expectA, expectB, expectC, expectD, expectE]

        for rule in rule_list:
            item_list = step_verify.get_item_list(rule)
            num = rule_list.index(rule)
            print("test", num+1)
            print("expect", expect_list[num])
            print("result", item_list)
            if item_list == expect_list[num]:
                print("判定OK")
            else:
                print("判定NG")
            print()


if __name__ == "__main__":
    unittest.main()
