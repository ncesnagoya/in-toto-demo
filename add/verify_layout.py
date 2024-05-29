import logging
import sys
from securesystemslib import interface
from securesystemslib.gpg import functions as gpg_interface

from in_toto import (
    KEY_TYPE_ECDSA,
    KEY_TYPE_ED25519,
    KEY_TYPE_RSA,
    SUPPORTED_KEY_TYPES,
    __version__,
    verifylib,
)
from in_toto.models.metadata import Metadata

LOG = logging.getLogger("in_toto")

def verify_layout(layout, layout_keys, key_types=None):

    if (layout_keys is None) :
        LOG.error("layout key is None")
    print("a")  
    try:
        LOG.info("Loading layout...")
        layout = Metadata.load(layout)
        print("b")

        layout_key_dict = {}
        if layout_keys is not None:
            LOG.info("Loading layout key(s)...")
            print("args.layout_keys: ", layout_keys, type(layout_keys))      
            print("layout_key_dict", layout_key_dict)              
            layout_key_dict.update(
                interface.import_publickeys_from_file(
                    layout_keys, key_types
                )
            )
        print("c")  
        verifylib.verify_metadata_signatures(layout, layout_key_dict)

    except Exception as e:
        LOG.error("(in-toto-verify) %s: %s", type(e).__name__, e)
        sys.exit(1)

    sys.exit(0)

