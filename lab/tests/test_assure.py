from pathlib import Path
import unittest
from assure import REQUIRED,effective_failures,config

class EffectivePolicyTests(unittest.TestCase):
    def setUp(self):
        self.port=40222
        self.folder=Path("/synthetic-lab")
        self.user="synthetic-user"
        self.fields={**REQUIRED,"port":str(self.port),"listenaddress":f"127.0.0.1:{self.port}",
                     "allowusers":self.user,"hostkey":str(self.folder/"host"),
                     "authorizedkeysfile":str(self.folder/"allow.pub")}
    def check(self,text):
        return effective_failures(text,self.port,self.user,self.folder/"host",self.folder/"allow.pub")
    def text(self,fields=None):
        return "\n".join(f"{k} {v}" for k,v in (fields or self.fields).items())
    def test_exact_policy(self):
        self.assertEqual(self.check(self.text()),[])
    def test_normalizes_keyword_case(self):
        self.assertEqual(self.check(self.text({k.upper():v for k,v in self.fields.items()})),[])
    def test_wildcard_and_extra_listener(self):
        altered=dict(self.fields,listenaddress=f"0.0.0.0:{self.port}")
        self.assertEqual(self.check(self.text(altered)),["listenaddress"])
        self.assertEqual(self.check(self.text()+f"\nlistenaddress [::]:{self.port}"),["listenaddress"])
    def test_missing_and_duplicate_required_values(self):
        altered=dict(self.fields);del altered["disableforwarding"]
        self.assertEqual(self.check(self.text(altered)),["disableforwarding"])
        self.assertEqual(self.check(self.text()+"\npasswordauthentication no"),["passwordauthentication"])
    def test_forwarding_password_drift(self):
        altered=dict(self.fields,disableforwarding="no",allowtcpforwarding="yes",passwordauthentication="yes")
        self.assertEqual(self.check(self.text(altered)),["allowtcpforwarding","disableforwarding","passwordauthentication"])
    def test_identity_paths_exact(self):
        altered=dict(self.fields,allowusers="another-user",authorizedkeysfile="/other-key")
        self.assertEqual(self.check(self.text(altered)),["allowusers","authorizedkeysfile"])
    def test_render_has_no_wildcard_or_match(self):
        body=config(self.folder,self.port,self.user)
        self.assertIn("ListenAddress 127.0.0.1\n",body)
        self.assertIn("MaxSessions 0\n",body)
        self.assertNotIn("Match ",body)
        self.assertNotIn("Include ",body)
        self.assertNotIn("0.0.0.0",body)
