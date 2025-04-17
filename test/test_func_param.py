# 2025.03.06 nosho test_func_XXX.py のパラメータ

import in_toto
from in_toto.models.layout import Layout, Step, Inspection


KARA = []

EXPECTED_MATERIALS = [
        ["MATCH", "src/update.c", "WITH", "PRODUCTS", "FROM", "code"],
        ["MATCH", "oss_lib/version/version.o", "WITH", "PRODUCTS", "FROM", "import"],
        ["DISALLOW", "*"]
    ]
EXP_NORMAL_P = [
    ["CREATE", "bin/update.out"],
    ["DISALLOW", "*"]
    ]

EXP_M_ALLOW = [
        ["ALLOW", "src/update.c"],
        ["MATCH", "oss_lib/version/version.o", "WITH", "PRODUCTS", "FROM", "import"],
        ["DISALLOW", "*"]
    ]
EXPECTED_PRODUCTS = [
        ["MATCH", "src/update.c", "WITH", "PRODUCTS", "FROM", "code"],
        # ["CREATE", "bin/update.c"],
        ["DISALLOW", "*"]
    ]
EXP_P_MODIFY = [
        ["MODIFY", "bin/update.c"],
        ["DISALLOW", "*"]
    ]
EXP_P_CREATE = [
        ["CREATE", "bin/update.c"],
        ["DISALLOW", "*"]
    ]
EXP_M_CREATE = [
    ["ALLOW", "bin/update.c"],
    ["DISALLOW", "*"]
    ]
EXP_P_DELETE = [
        ["DELETE", "src/update.c"],
        ["ALLOW", "src/update.c"],
        ["DISALLOW", "*"]
    ]
EXP_M_DELETE = [
        ["ALLOW", "src/update.c"],
        ["DISALLOW", "*"]
    ]
EXP_P_REQUIRE = [
    ["REQUIRE", "bin/update.txt"],
    ]
EXPECTED_COMMAND = ["make"]
PUBKEY = ["be06db20cdcfd928a905c0b7ede61a27eeaa60b6dbdaee9dd9fb2ebf6f393fbd"]
THRESHOLD = 1
MATERIALS_DICT = {  # src/update.c': {'sha256': '036...変更後
    'src/update.c': {'sha256': '0361f3c6e3176712ab3175ea4996095979f139eefab394e2c05452a0585ab2b8'},
    'oss_lib/version/version.o': {'sha256': '95ea1fb75b123b2a3defe6cf2c95a9acd23c9542ac3d1d0b8adffd6dd616df0f'}
    }
MATERIALS_DICT2 = {
    'src/update.c': {'sha256': '0361f3c6e3176712ab3175ea4996095979f139eefab394e2c05452a0585ab2b8'},
    }
MATERIALS_DICT3 = {}
MATERIALS_DICT_NONE = {
    'src/update.c': {'sha256': None},
    'oss_lib/version/version.o': {'sha256': '95ea1fb75b123b2a3defe6cf2c95a9acd23c9542ac3d1d0b8adffd6dd616df0f'}
    }
MATERIALS_DICT4 = {     # src/update.c": {"sha256": "447...変更前
    "src/update.c": {"sha256": "44741bc47010597ff48f73900787a88786d78528aff4b229a508828bca401ee5"},
}
MATERIALS_DICT5 = {
    "bin/delete.py": {"sha256": "44741bc47010597ff48f73900787a88786d78528aff4b229a508828bca401ee5"},
}
MATERIALS_DICT6 = {'bin/update.out': {'sha256': 'c9880f96594cc75a5765cbaa0d82ccdcd765d414c953d8c98fdf973f339945b3'}}

LAYOUT_STEP_MATCH = {
    "_type": "step",
    "expected_command": ["make"],
    "expected_materials": [
        ["MATCH", "src/update.c", "WITH", "PRODUCTS", "FROM", "code"],
        ["MATCH", "oss_lib/version/version.o", "WITH", "PRODUCTS", "FROM", "import"],
        ["DISALLOW", "*"]
    ],
    "expected_products": [
        ["MATCH", "src/update.c", "WITH", "PRODUCTS", "FROM", "code"],
        # ["MATCH", "bin/update.out"],   # CREATEからMATCHへ変更
        ["DISALLOW", "*"]
    ],
    "name": "build",
    "pubkeys": [
        "be06db20cdcfd928a905c0b7ede61a27eeaa60b6dbdaee9dd9fb2ebf6f393fbd"
    ],
    "threshold": 1
}

LAYOUT_STEP = {
    "_type": "step",
    "expected_command": ["make"],
    "expected_materials": [
        ["MATCH", "src/update.c", "WITH", "PRODUCTS", "FROM", "code"],
        ["MATCH", "oss_lib/version/version.o", "WITH", "PRODUCTS", "FROM", "import"],
        ["DISALLOW", "*"]
    ],
    "expected_products": [
        # ["MATCH", "src/update.c", "WITH", "PRODUCTS", "FROM", "code"],
        ["CREATE", "bin/update.out"],   # CREATEからMATCHへ変更
        ["DISALLOW", "*"]
    ],
    "name": "build",
    "pubkeys": [
        "be06db20cdcfd928a905c0b7ede61a27eeaa60b6dbdaee9dd9fb2ebf6f393fbd"
    ],
    "threshold": 1
}

LAYOUT_INSPECT = {
    "_type": "inspection",
    "expected_materials": [
        ["MATCH", "update.tar.gz", "WITH", "PRODUCTS", "FROM", "package"],
        ["DISALLOW", "*"]
    ],
    "expected_products": [
        ["MATCH", "bin/update.out", "WITH", "PRODUCTS", "FROM", "build"],
        ["ALLOW", "ecu01.pub"],
        ["ALLOW", "root.layout"],
        ["ALLOW", "update.tar.gz"],
        ["DISALLOW", "*"]
    ],
    "name": "untar",
    "run": ["tar", "-xzvf", "update.tar.gz"]
    }

# LAYOUT_PATH = "t_create_layout.py"
NAME = "build"
NAME_INSPECT = "untar"

# materials test_args()用
# 引数チェック用
NONE_ARG = None
INT_ARG = 123
STR_ARG = "False"
INSPECT = False
LINK_DIR = "link_metadata"
EXCLUDE = None
STR_EXCLUDE = "*.tmp"
BASE_P = None
NORMALIZE = False
LSTRIP = None

ARG_SET01 = [NAME, INSPECT, LINK_DIR, EXCLUDE, BASE_P, NORMALIZE, LSTRIP]
ARG_SET02 = [NAME_INSPECT, True, LINK_DIR, EXCLUDE, BASE_P, NORMALIZE, LSTRIP]
ARG_SET03 = ["fetch", INSPECT, LINK_DIR, EXCLUDE, BASE_P, NORMALIZE, LSTRIP]

ARG_SET12 = [NONE_ARG, INSPECT, LINK_DIR, EXCLUDE, BASE_P, NORMALIZE, LSTRIP]
ARG_SET13 = [INT_ARG, INSPECT, LINK_DIR, EXCLUDE, BASE_P, NORMALIZE, LSTRIP]
ARG_SET15 = [NAME_INSPECT, STR_ARG, LINK_DIR, EXCLUDE, BASE_P, NORMALIZE, LSTRIP]
ARG_SET16 = [NAME, INSPECT, INT_ARG, EXCLUDE, BASE_P, NORMALIZE, LSTRIP]
ARG_SET17 = [NAME, INSPECT, LINK_DIR, STR_EXCLUDE, BASE_P, NORMALIZE, LSTRIP]
ARG_SET18 = [NAME, INSPECT, LINK_DIR, EXCLUDE, BASE_P, STR_ARG, LSTRIP]
ARG_SET19 = [NAME, INSPECT, LINK_DIR, EXCLUDE, BASE_P, NORMALIZE, LINK_DIR]
ARG_SET20 = [NAME, INSPECT, LINK_DIR, EXCLUDE, INT_ARG, NORMALIZE, LSTRIP]

# Layout test_args()用
NONE = None
VER_KEYS = ["owner_ecu01/ecu01.pub"]
GPG_KEYID = ["E99443CD471EC4E6522C3BE4A5D47135808F386E"]
GPG_HOME = "/home/vagrant/.gnupg"
STR_KEY = "owner_ecu01/ecu01.pub"
INT_KEY = 123
LIST_KEY = ["E99443CD471EC4E6522C3BE4A5D47135808F386E"]
GPG_KEYID_STR = "E99443CD471EC4E6522C3BE4A5D47135808F386E"
GPG_ERR = "E99443CD471EC4E6522C3BE4A5D47135806"
GPG_STR = "invalid_key"

LAY_ARG_SET01 = [VER_KEYS, NONE, NONE]
LAY_ARG_SET02 = [NONE, GPG_KEYID, GPG_HOME]
LAY_ARG_SET03 = [VER_KEYS, GPG_KEYID, GPG_HOME]
LAY_ARG_SET04 = [VER_KEYS, NONE, NONE]
LAY_ARG_SET05 = [VER_KEYS, NONE, NONE]
LAY_ARG_SET06 = [VER_KEYS, NONE, NONE]
LAY_ARG_SET07 = [VER_KEYS, NONE, NONE]
LAY_ARG_SET08 = [VER_KEYS, NONE, NONE]
LAY_ARG_SET09 = [INT_KEY, NONE, NONE]
LAY_ARG_SET10 = [NONE, LIST_KEY, GPG_HOME]
LAY_ARG_SET11 = [NONE, GPG_KEYID, INT_KEY]

LAY_ARG_SET12 = [NONE, GPG_STR, GPG_HOME]
LAY_ARG_SET13 = [STR_KEY, NONE, None]
NONE_ARG_SET14 = [None, None, None]

# command test用

CMD_ARGS = ["echo", "hello"]
CMD_TIMEOUT = ["sleep", "10"]
INT_CMD = 123
TIMEOUT = 1
DEFAULT_TIME = in_toto.settings.LINK_CMD_EXEC_TIMEOUT

CMD_ARG_SET01 = [CMD_ARGS, True, DEFAULT_TIME]
CMD_ARG_SET02 = [None, True, DEFAULT_TIME]
CMD_ARG_SET03 = [CMD_ARGS, False, DEFAULT_TIME]
CMD_ARG_SET04 = [INT_CMD, True, DEFAULT_TIME]
CMD_ARG_SET05 = [CMD_TIMEOUT, True, TIMEOUT]
CMD_ARG_SET06 = [EXPECTED_COMMAND, True, DEFAULT_TIME]

# create_link用
PRODUCTS_DICT01 = {"bin/update.out": {"sha256": "c9880f96594cc75a5765cbaa0d82ccdcd765d414c953d8c98fdf973f339945b3"}}
STR_ARG = "sample"
FUNC_KEY = "functionary_build/build"
TEST = "test"
BYPRODUCTS = {"stdout": "stdout_str", "stderr": "stderr_str", "return-value": "return_code",}

# LINK_ARG_SET_A: [name, materials_dict, products_dict, link_cmd_args]
LINK_ARG_SET_A01 = [TEST, MATERIALS_DICT2, PRODUCTS_DICT01, CMD_ARGS]
LINK_ARG_SET_A05 = ["", MATERIALS_DICT2, PRODUCTS_DICT01, CMD_ARGS]
LINK_ARG_SET_A06 = [INT_CMD, MATERIALS_DICT2, PRODUCTS_DICT01, CMD_ARGS]
LINK_ARG_SET_A07 = [TEST, STR_ARG, PRODUCTS_DICT01, CMD_ARGS]
LINK_ARG_SET_A08 = [TEST, MATERIALS_DICT2, STR_ARG, CMD_ARGS]
LINK_ARG_SET_A09 = [TEST, MATERIALS_DICT2, PRODUCTS_DICT01, STR_ARG]

# compact_json~byproducts
# LINK_ARG_SET_B: [compact_json, record_environment, metadata_directory, use_dsse, signing_key, byproducts]
LINK_ARG_SET_B01 = [False, False, None, True, FUNC_KEY, {}]
LINK_ARG_SET_B03 = [False, True, None, True, FUNC_KEY, {}]
LINK_ARG_SET_B04 = [False, False, TEST, True, FUNC_KEY, {}]
LINK_ARG_SET_B10 = ["true", False, None, False, FUNC_KEY, {}]
LINK_ARG_SET_B11 = [False, "True", None, True, FUNC_KEY, {}]
LINK_ARG_SET_B12 = [False, False, None, False, FUNC_KEY, {}]
LINK_ARG_SET_B13 = [False, False, None, True, None, {}]
LINK_ARG_SET_B14 = [False, False, None, True, FUNC_KEY, BYPRODUCTS]
LINK_ARG_SET_B15 = [True, False, None, False, FUNC_KEY, {}]

# gpg関連引数３つ
# LINK_ARG_SET_C: [gpg_keyid, gpg_use_default, gpg_home]
LINK_ARG_SET_C01 = [None, False, None]

# products検証用arg_set
P_ARG_SET01 = [NAME, EXPECTED_MATERIALS, EXP_NORMAL_P, PUBKEY, EXPECTED_COMMAND]

# execute_step用arg_set
# LAYOUT_KEY_SET = [None, None, ]
LINK_KEY_SET01 = [None, None, FUNC_KEY]
LINK_KEY_SET02 = [GPG_KEYID_STR, GPG_HOME, None]


DEFAULT_LAYOUT = Layout.read({
 "_type": "layout",
 "expires": "2025-04-27T17:48:21Z",
 "inspect": [
  {
   "_type": "inspection",
   "expected_materials": [
    [
     "MATCH",
     "update.tar.gz",
     "WITH",
     "PRODUCTS",
     "FROM",
     "package"
    ],
    [
     "DISALLOW",
     "*"
    ]
   ],
   "expected_products": [
    [
     "MATCH",
     "bin/update.out",
     "WITH",
     "PRODUCTS",
     "FROM",
     "build"
    ],
    [
     "ALLOW",
     "ecu01.pub"
    ],
    [
     "ALLOW",
     "root.layout"
    ],
    [
     "ALLOW",
     "update.tar.gz"
    ],
    [
     "DISALLOW",
     "*"
    ]
   ],
   "name": "untar",
   "run": [
    "tar",
    "-xzvf",
    "update.tar.gz"
   ]
  }
 ],
 "keys": {
  "210dcc50ed4dd534fca6dcf71e4ea8bd36b399d1098c3116bcd53004784f16ae": {
   "keyid": "210dcc50ed4dd534fca6dcf71e4ea8bd36b399d1098c3116bcd53004784f16ae",
   "keytype": "rsa",
   "keyval": {
    "public": "-----BEGIN PUBLIC KEY-----\nMIIBojANBgkqhkiG9w0BAQEFAAOCAY8AMIIBigKCAYEA0Zfzonp3/FScaIP+KKuz\nB+OZNFpjbVGWjm3leqnFqHYLqrLcCw5KhlXpycJqoSvZBpO+PFCksUx8U/ryklHG\nVoDiB84pRkvZtBoVaA4b4IHDIhz1K5NqkJgieya4fwReTxmCW0a9gH7AnDicHBCX\nlzMxqEdt6OKMV5g4yjKaxf8lW72O1gSI46GSIToo+Z7UUgs3ofaM5UFIcczgCpUa\n5kEKocB6cSZ9U8PKRLSs0xO0ROjrcOTsfxMs8eV4bsRCWY5mAq1WM9EHDSV9WO8g\nqrRmanC4enNqa8jU4O3zhgJVegP9A01r9AwNt6AqgPSikwhXN/P4v1FMYV+R6N3b\nS1lsVWRAnwBq5RFz5zVvcY88JEkHbrcBqP/A4909NXae1VMXmnoJb4EzGAkyUySB\na+fHXAVJgzwyv3I48d/OIjH8NWcVmM/DQL7FtcJk3tp0YUjY5wNpcbQTnLzURtlU\nsd+MtGuvdlDxUUvtUYCIVKRdS8UzYnTPjI2xzeoSHZ2ZAgMBAAE=\n-----END PUBLIC KEY-----\n"
   },
   "scheme": "rsassa-pss-sha256"
  },
  "51cedfad4213b548401764981fc415ec80cb401e62a0414cc2192a91047ad913": {
   "keyid": "51cedfad4213b548401764981fc415ec80cb401e62a0414cc2192a91047ad913",
   "keytype": "rsa",
   "keyval": {
    "public": "-----BEGIN PUBLIC KEY-----\nMIIBojANBgkqhkiG9w0BAQEFAAOCAY8AMIIBigKCAYEAm2z49MDn76up0T88gf9Q\npeadA8rfKBjRiiiyjKeMPGrQMiYfmoAhCqiqBy2sOZBKpj8AwXcQGjQHbqJDUW02\nExYUeCTYDufPVOAcQn2yyh6X05qaBTOIOl140qYVMqCeUG3Me8oHWOF0KmeNq8RK\nb0lcSbo6QctahB/4fAqhOS9zJx1cjo6AkHdTGl0n4Fw9AA/1qpGwlKoVJTGu4I9O\n2pmflfRsQ884mz3YpecKZHEJysHaqWf/QWWJ5h8MgMq8p6LkUziIpNkNc6eqVrpn\nBojfUtwalpU5qWFuSdH0l/jCceIN1/8Jr8rp9DamdGJoZkVahzEAKu9LFbGH9bgO\ndducwUfF1zw6rSi1DnrM9wcbtAuApjZl841chVJhPv9D/W9pQ8SrHh4zu65I0kgr\nTUQW2E1Kzg7HdkDJ/p4pW/K0CqebyNqSfic24vbPxtI0QyMDIBZQUN23rlNdY8T6\nlK8UQHXyitLkcyrwSU8IyUlcPrZrAbKJs0JZS186ju1ZAgMBAAE=\n-----END PUBLIC KEY-----\n"
   },
   "scheme": "rsassa-pss-sha256"
  },
  "be06db20cdcfd928a905c0b7ede61a27eeaa60b6dbdaee9dd9fb2ebf6f393fbd": {
   "keyid": "be06db20cdcfd928a905c0b7ede61a27eeaa60b6dbdaee9dd9fb2ebf6f393fbd",
   "keytype": "rsa",
   "keyval": {
    "public": "-----BEGIN PUBLIC KEY-----\nMIIBojANBgkqhkiG9w0BAQEFAAOCAY8AMIIBigKCAYEAzgLBsMFSgwBiWTBmVsyW\n5KbJwLFSodAzdUhU2Bq6SdRz/W6UOBGdojZXibxupjRtAaEQW/eXDe+1CbKg6ENZ\nGt2D9HGFCQZgQS8ONgNDQGiNxgApMA0T21AaUhru0vEofzdN1DfEF4CAGv5AkcgK\nsalhTyONervFIjFEdXGelFZ7dVMV3Pp5WkZPG0jFQWjnmDZhUrtSxEtqbVghc3kK\nAUj9Ll/3jyi2wS92Z1j5ueN8X62hWX2xBqQ6nViOMzdujkoiYCRSwuMLRqzW2CbT\nL8hF1+S5KWKFzxl5sCVfpPe7V5HkgEHjwCILXTbCn2fCMKlaSbJ/MG2lW7qSY2Ro\nwVXWkp1wDrsJ6Ii9f2dErv9vJeOVZeO9DsooQ5EuzLCfQLEU5mn7ul7bU7rFsb8J\nxYOeudkNBatnNCgVMAkmDPiNA7E33bmL5ARRwU0iZicsqLQR32pmwdap8PjofxqQ\nk7Gtvz/iYzaLrZv33cFWWTsEOqK1gKqigSqgW9T26wO9AgMBAAE=\n-----END PUBLIC KEY-----\n"
   },
   "scheme": "rsassa-pss-sha256"
  },
  "e56196390c7b1db3550f8cc8c76839259eed6aa3de4e52aeeeb1453bb6ac02f0": {
   "keyid": "e56196390c7b1db3550f8cc8c76839259eed6aa3de4e52aeeeb1453bb6ac02f0",
   "keytype": "rsa",
   "keyval": {
    "public": "-----BEGIN PUBLIC KEY-----\nMIIBojANBgkqhkiG9w0BAQEFAAOCAY8AMIIBigKCAYEAmpAo8sIwo325UKLheLN6\n+gBMFFXq2Ng4EJ6+YX3cTKpr7rAvVCUVdcVqNFAqEMNF4mlFFpt5fK5u+3MyBdpe\nfjRnHwRLKf2Pn4K1+Jbx1kybnZi+a4li9aSU+B/2RHav/NU0UwDP8LDUk4ap6tXw\nz0wtyR92L9ymBDTitBTSptxEhzcZWrrD9PzyN6COcsa335bRPlEKuKxpfdH3NzH9\nBcUAphjOYZ/HOx9UPT01emfVPr/tkYPWgCk2lJIm8/YiOSqgG3NycqOom2v4OP+W\nGJ4UnhO/7TDCq8ZgesvJSCKMlb5F2RkYzV3crOkQtrmzXaK2ovy2beggZCXkR9Qk\ncuW9tfnyavGHVmMS+hHIzHOVtUhd1DzrkByr0vZqrTz6Bbpg7rf+uSlAhtnhmd4E\n+eOJX4UQbtVnP3uTvHkrahbnKZLcPS+5Jdl5hFEam4tuZo/Te5tt+SjR71i5HnZl\nhrgklN66sYKVuwldznq0AtTpsqFYM0ksmurzMc8+fW41AgMBAAE=\n-----END PUBLIC KEY-----\n"
   },
   "scheme": "rsassa-pss-sha256"
  }
 },
 "readme": "",
 "steps": [
  {
   "_type": "step",
   "expected_command": [],
   "expected_materials": [],
   "expected_products": [],
   "name": "import",
   "pubkeys": [
    "51cedfad4213b548401764981fc415ec80cb401e62a0414cc2192a91047ad913"
   ],
   "threshold": 1
  },
  {
   "_type": "step",
   "expected_command": [],
   "expected_materials": [],
   "expected_products": [],
   "name": "ex_code",
   "pubkeys": [
    "210dcc50ed4dd534fca6dcf71e4ea8bd36b399d1098c3116bcd53004784f16ae"
   ],
   "threshold": 1
  },
  {
   "_type": "step",
   "expected_command": [],
   "expected_materials": [],
   "expected_products": [],
   "name": "makefile",
   "pubkeys": [
    "be06db20cdcfd928a905c0b7ede61a27eeaa60b6dbdaee9dd9fb2ebf6f393fbd"
   ],
   "threshold": 1
  },
  {
   "_type": "step",
   "expected_command": [
    "bash",
    "src/updatescript.sh"
   ],
   "expected_materials": [
    [
     "DELETE",
     "src/update.c"
    ],
    [
     "DISALLOW",
     "*"
    ]
   ],
   "expected_products": [
    [
     "DELETE",
     "src/update.c"
    ],
    [
     "DISALLOW",
     "*"
    ]
   ],
   "name": "code",
   "pubkeys": [
    "210dcc50ed4dd534fca6dcf71e4ea8bd36b399d1098c3116bcd53004784f16ae"
   ],
   "threshold": 1
  },
  {
   "_type": "step",
   "expected_command": [
    "make"
   ],
   "expected_materials": [
    [
     "ALLOW",
     "bin/delete.py"
    ],
    [
     "DISALLOW",
     "*"
    ]
   ],
   "expected_products": [
    [
     "DELETE",
     "bin/delete.py"
    ],
    [
     "DISALLOW",
     "*"
    ]
   ],
   "name": "build",
   "pubkeys": [
    "be06db20cdcfd928a905c0b7ede61a27eeaa60b6dbdaee9dd9fb2ebf6f393fbd"
   ],
   "threshold": 1
  },
  {
   "_type": "step",
   "expected_command": [
    "tar",
    "-cvzf",
    "update.tar.gz",
    "bin/update.out",
    "oss_lib/hello/libhello.so"
   ],
   "expected_materials": [
    [
     "MATCH",
     "bin/update.out",
     "WITH",
     "PRODUCTS",
     "FROM",
     "build"
    ],
    [
     "MATCH",
     "oss_lib/hello/libhello.so",
     "WITH",
     "PRODUCTS",
     "FROM",
     "import"
    ],
    [
     "DISALLOW",
     "*"
    ]
   ],
   "expected_products": [
    [
     "REQUIRE",
     "update.tar.gz"
    ]
   ],
   "name": "package",
   "pubkeys": [
    "e56196390c7b1db3550f8cc8c76839259eed6aa3de4e52aeeeb1453bb6ac02f0"
   ],
   "threshold": 1
  }
 ]
})

