import unittest,tempfile,sqlite3,json,os
from pathlib import Path
from datetime import datetime,timezone
from server import password_hash,verify_password,issue,valid,load_sources,overview
from collect_folio import collect,write
class Tests(unittest.TestCase):
 def test_auth(self):
  s=b's'*32;h=password_hash('a secure test passphrase');self.assertTrue(verify_password('a secure test passphrase',h));self.assertFalse(verify_password('wrong',h));t=issue(s,1000);self.assertTrue(valid(t,s,1001));self.assertFalse(valid(t+'x',s,1001));self.assertFalse(valid(t,s,1000+28800))
 def test_folio(self):
  with tempfile.TemporaryDirectory() as tmp:
   p=Path(tmp)/'test.sqlite';db=sqlite3.connect(p);db.executescript("CREATE TABLE owners(id TEXT,name TEXT,created INTEGER);CREATE TABLE authkit_identities(owner TEXT,provider TEXT,email TEXT,display_name TEXT);INSERT INTO owners VALUES('test','social_test',1700000000000);INSERT INTO authkit_identities VALUES('test','apple','test@example.invalid','Example');CREATE TABLE notes(secret TEXT);INSERT INTO notes VALUES('MUST NEVER EXPORT');");db.commit();db.close();d=collect(p);self.assertEqual(d['accounts'],1);self.assertEqual(d['users'][0]['email'],'test@example.invalid');self.assertNotIn('MUST NEVER EXPORT',json.dumps(d));write(d,Path(tmp)/'folio.json');sources=load_sources(Path(tmp));self.assertEqual(sources[0]['accounts'],1);self.assertIsNone(sources[1]['accounts']);self.assertNotIn('users',overview(sources)[0])
 def test_nerve(self):
  with tempfile.TemporaryDirectory() as tmp:
   p=Path(tmp)/'nerve.json';p.write_text(json.dumps({'app':'nerve','updated_at':datetime.now(timezone.utc).isoformat(),'accounts':1,'users':[{'name':'Doctor','role':'doctor','private':'no'},{'name':'Patient','role':'patient'}]}));r=load_sources(Path(tmp))[1];self.assertEqual(len(r['users']),1);self.assertNotIn('private',r['users'][0])
if __name__=='__main__':unittest.main()
