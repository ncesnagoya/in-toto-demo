#in-toto/Dockerfiles/samples/complete_sample.py

from in_toto.models.layout import Layout, Step
from in_toto.models.metadata import Metablock
from securesystemslib import interface

# generate root key (project owner key)
#interface.generate_and_write_unencrypted_rsa_keypair("owner")
#key_owner = interface.import_rsa_privatekey_from_file("project_owner")

# Generate two functionary keys
#interface.generate_and_write_unencrypted_rsa_keypair("funcA")
#key_funcA = interface.import_rsa_publickey_from_file("functionaryA")
#interface.generate_and_write_unencrypted_rsa_keypair("funcB")
#key_funcB = interface.import_rsa_publickey_from_file("functionaryB")
interface.generate_and_write_unencrypted_rsa_keypair("funcC")
#key_funcC = interface.import_rsa_publickey_from_file("functionaryC")
#interface.generate_and_write_unencrypted_rsa_keypair("funcZ")
#interface.generate_and_write_unencrypted_rsa_keypair("funcZ")
#key_funcZ = interface.import_rsa_publickey_from_file("keys")
interface.generate_and_write_unencrypted_rsa_keypair("funcS")
#key_funcS = interface.import_rsa_publickey_from_file("keys")