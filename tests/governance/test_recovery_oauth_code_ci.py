import hashlib
"""Execute actual CI phase shells with owned files and fixed process collaborators.
No database, Docker, native fixture or binary execution is performed.
"""
from pathlib import Path
import copy,json,os,re,shlex,shutil,subprocess,sys,tempfile,textwrap,unittest
from unittest.mock import patch
ROOT=Path(__file__).resolve().parents[2]


def _full_trigger_contract(raw,relative):
 # CURRENT invocation remains full-only and exact-head bound. The old PR
 # filter below is immutable historical metadata DATA, never source authority.
 import importlib.util,yaml
 spec=importlib.util.spec_from_file_location('focused_contract_DATA',ROOT/'scripts/ci/focused_workflows.py')
 contract=importlib.util.module_from_spec(spec);spec.loader.exec_module(contract)
 contract.focused_contract(yaml.load(raw,Loader=yaml.BaseLoader),Path(relative).name)
 inventory=contract.inventory(ROOT)
 assert inventory['focused_full_workflows']==12 and inventory['release_full_workflows']==13
 old=subprocess.check_output(['git','--no-replace-objects','-C',str(ROOT),'show',
  '7b23c47e329f32e4fe083d0efa23fd82d6eefe6f:'+relative],timeout=10)
 historical=yaml.safe_load(old);events=historical.get('on',historical.get(True))
 return events['pull_request']['paths']

sys.path.insert(0,str(ROOT/'scripts/governance'))
import project_oauth_code_failure as projector
import check_recovery_oauth_code_producer_v1 as code_gate
import test_native_organization as base_template
ATOMIC=ROOT/'.github/workflows/atomic-feature-regressions.yml'
FOCUSED=ROOT/'.github/workflows/oauth-code-producer-focused.yml'
REVIEWED_POLICY_FIXTURES={
 'support/governance/native-organization/test-native-organization-mysql.php':{'bytes':39959,'sha256':'3ae6699231f460351bf205fb4bc62f48668cbf56386e671fa9ade8ec224f9c02'},
 'support/governance/native-execution/project-policy-negative-cases.php':{'bytes':9548,'sha256':'52bd347a06c32c3448730e802f61ec632ded251fd2c9161baf39ba893786a33d'},
}
def reviewed_policy_fixture(root,name,raw=None):
 # These are two reviewed isolated fixtures, not a general source exception.
 import project_description_admission_delta as current
 def need(value):
  if not value:raise ValueError('unreviewed native policy fixture source')
 def pin(value):return {'bytes':len(value),'sha256':hashlib.sha256(value).hexdigest()}
 need(name in REVIEWED_POLICY_FIXTURES)
 current.assert_current_recipe(root)
 path=root/name
 need(not path.is_symlink()and path.stat().st_mode&0o7777==0o644)
 actual=current.description.checked_bytes(path)
 if raw is None:raw=actual
 need(type(raw)is bytes and raw==actual)
 git=lambda revision:subprocess.check_output(['/usr/bin/git','--no-replace-objects','-C',str(root),'show',revision+':'+name])
 need(raw==git(current.TARGET))
 driver='support/governance/native-organization/test-native-organization-mysql.php'
 admitted_prior=None
 if name==driver:
  # Keep the exact reviewed pre-N11 39959/3ae fixture as immutable evidence.
  need(pin(git('7a9c45c68a3632b7163071a9668c75b3c85c1491'))==REVIEWED_POLICY_FIXTURES[name])
  # This existing reader captures actual FD0644 bytes, validates current m/R
  # source roles, then returns only the exact whole actual20b 12f PHP source.
  from check_recovery_file_parent_policy import admitted_native_driver_source
  admitted_prior=admitted_native_driver_source(Path(root),raw)
 else:
  need(pin(raw)==REVIEWED_POLICY_FIXTURES[name])
 legacy=git('b93916d8a2beb4a9ab28ea1769692c0839cfc60b')
 need(legacy==git('060ac7f2b631cc5964f28cd783082dd6e2fb1565'))
 if name==driver:need(admitted_prior==legacy)
 registry=json.loads(current.description.checked_bytes(root/'support/governance/source-operation/registry-v1.json'))
 need(registry['entries'][name]==pin(legacy))
 need(registry['successor_entries'][name]=={'baseline':pin(legacy),'current':pin(raw)})
 if name in current.CURRENT_METADATA:
  need(current._normalize_metadata(name,raw)==legacy)
 return legacy
REVIEWED_MEDIA_CLIENT_PATHS=frozenset({'support/governance/native-organization/http-fixture/client/main.go','support/governance/native-organization/http-fixture/client/main_test.go'})
REVIEWED_REGISTRY_APPEND_PATHS=frozenset({'tests/governance/private_mail_ci/make_config.py', 'support/governance/recovery/tests/borrowed-driver-cleanup-host.php', 'tests/contract/config/notifications.php', 'tests/governance/test_recovery_file_parent_gate.py', 'support/governance/recovery/tests/conduit-driver-cleanup-host.php', 'support/governance/recovery/tests/session-cleanup-gate-host.php', 'tests/governance/private_mail_ci/runtime.py', 'tests/governance/test_private_calendar_wire.py', 'support/governance/native-organization/http-fixture/client/main.go', 'tests/governance/test_recovery_session_lease_focused.py', 'support/governance/native-organization/http-fixture/client/main_test.go', 'tests/governance/test_notice_history_lifecycle.py', 'tests/governance/test_recovery_assessment_current.py'})
def actual20b_appended_baselines(root):
 # One actual Git object batch, not hundreds of per-row subprocesses.
 names=sorted(REVIEWED_REGISTRY_APPEND_PATHS)
 query=''.join('20b138b4cd9a2cf61522613b4a8e5e21eca7341b:'+name+'\n'for name in names).encode()
 raw=subprocess.check_output(['/usr/bin/git','--no-replace-objects','-C',str(root),'cat-file','--batch'],input=query)
 offset=0;result={}
 for name in names:
  end=raw.find(b'\n',offset)
  if end<0:raise ValueError('reviewed baseline Git header missing')
  fields=raw[offset:end].split();offset=end+1
  if len(fields)!=3 or fields[1]!=b'blob' or not re.fullmatch(b'[a-f0-9]{40}',fields[0]) or not fields[2].isdigit():raise ValueError('reviewed baseline Git type refused')
  size=int(fields[2])
  if not 0<size<=1048576 or len(raw)<offset+size+1 or raw[offset+size:offset+size+1]!=b'\n':raise ValueError('reviewed baseline Git size refused')
  body=raw[offset:offset+size];offset+=size+1
  if hashlib.sha1(b'blob '+str(size).encode()+b'\x00'+body).hexdigest().encode()!=fields[0]:raise ValueError('reviewed baseline Git object refused')
  result[name]={'bytes':size,'sha256':hashlib.sha256(body).hexdigest()}
 if offset!=len(raw):raise ValueError('reviewed baseline Git trailing bytes refused')
 return result

def assert_reviewed_registry_baselines(entries,main_entries,actual13):
 # Pure test-contract check only; actual caller first authenticates current recipe.
 if type(entries)is not dict or type(main_entries)is not dict or type(actual13)is not dict or len(main_entries)!=450 or set(actual13)!=REVIEWED_REGISTRY_APPEND_PATHS or set(main_entries)&REVIEWED_REGISTRY_APPEND_PATHS:raise ValueError('reviewed baseline domains refused')
 if set(entries)!=set(main_entries)|REVIEWED_REGISTRY_APPEND_PATHS:raise ValueError('reviewed baseline exact union refused')
 if any(entries[path]!=row for path,row in main_entries.items())or any(entries[path]!=actual13[path]for path in REVIEWED_REGISTRY_APPEND_PATHS):raise ValueError('reviewed baseline original or appended bytes changed')
def reviewed_media_client_fixture(root,name,raw=None):
 # Test-only closed two-path role proof. Not a filename suffix/directory exception.
 import project_description_admission_delta as current
 from check_recovery_file_parent_policy import read_native_driver_checked
 from check_completion import strict_object
 def need(value):
  if not value:raise ValueError('unreviewed media client source role')
 def pin(value):return {'bytes':len(value),'sha256':hashlib.sha256(value).hexdigest()}
 need(name in REVIEWED_MEDIA_CLIENT_PATHS)
 root=Path(root);current.assert_current_recipe(root)
 actual=read_native_driver_checked(root/name)
 if raw is None:raw=actual
 need(type(raw)is bytes and raw==actual)
 git=lambda revision:subprocess.check_output(['/usr/bin/git','--no-replace-objects','-C',str(root),'show',revision+':'+name])
 need(raw==git(current.TARGET))
 legacy=git('20b138b4cd9a2cf61522613b4a8e5e21eca7341b')
 need(legacy==git('7a9c45c68a3632b7163071a9668c75b3c85c1491'))
 registry_path='support/governance/source-operation/registry-v1.json'
 registry_raw=current.description.checked_bytes(root/registry_path)
 current._exact(registry_raw,current.CURRENT_METADATA[registry_path])
 registry=json.loads(registry_raw,object_pairs_hook=strict_object)
 need(registry['schema']=='source-operation-registry-v1'and registry['source_revision']=='20b138b4cd9a2cf61522613b4a8e5e21eca7341b'and registry['source_tree']=='74ca6114980547fceb27aedf3a2464a4518fcc91')
 need(name not in current.CURRENT_METADATA)
 main_registry_raw=subprocess.check_output(['/usr/bin/git','--no-replace-objects','-C',str(root),'show','7a9c45c68a3632b7163071a9668c75b3c85c1491:'+registry_path])
 main_registry=json.loads(main_registry_raw,object_pairs_hook=strict_object)
 assert_reviewed_registry_baselines(registry['entries'],main_registry['entries'],actual20b_appended_baselines(root))
 need(registry['entries'][name]==pin(legacy))
 need(registry['successor_entries'][name]=={'baseline':pin(legacy),'current':pin(raw)})
 current.assert_current_recipe(root)
 return name
REVIEWED_CONDUIT_CLEANUP_PATH='support/governance/recovery/tests/conduit-driver-cleanup-host.php'
REVIEWED_CLEANUP_FIXTURE_PINS={'support/governance/recovery/tests/conduit-driver-cleanup-host.php': {'baseline': {'bytes': 3072, 'sha256': '8a9bc2f82d34436607e5e8dac77abf7deba4aae71c293710cc4783db3a5ff949'}, 'current': {'bytes': 3092, 'sha256': 'ec6488145f2a07459a70cf63e607a047466968eaa4c7b2847bb731f02a8c3c0c'}}, 'support/governance/recovery/tests/borrowed-driver-cleanup-host.php': {'baseline': {'bytes': 3009, 'sha256': 'dea1408c1aaf6ce7a82986ced736e9fd6fdc30601ae9cab5224e929acf9117df'}, 'current': {'bytes': 3029, 'sha256': 'df001641908c2c09d224a725bb1d5cfc7c48e321dab8919ac664aa149844e5d5'}}, 'support/governance/recovery/tests/session-cleanup-gate-host.php': {'baseline': {'bytes': 10667, 'sha256': 'ea6190b000afa2f96e60ea23a71a77bd02cc1df8d882e280a22bb05df84e03f5'}, 'current': {'bytes': 10687, 'sha256': '6f5d0fce90640dec303ba3a7b6fa8fd75ae34fbbb9b86e1663ad982a8ca8e873'}}}
def assert_reviewed_conduit_cleanup_role(registry,legacy,raw,*,name=REVIEWED_CONDUIT_CLEANUP_PATH):
 if name not in REVIEWED_CLEANUP_FIXTURE_PINS:raise ValueError('unknown cleanup fixture name')
 pin=lambda value:{'bytes':len(value),'sha256':hashlib.sha256(value).hexdigest()}
 if pin(legacy)!=REVIEWED_CLEANUP_FIXTURE_PINS[name]['baseline']or pin(raw)!=REVIEWED_CLEANUP_FIXTURE_PINS[name]['current']or registry['entries'].get(name)!=pin(legacy)or registry['successor_entries'].get(name)!={'baseline':pin(legacy),'current':pin(raw)}:
  raise ValueError('unreviewed conduit cleanup fixture role')

def reviewed_conduit_cleanup_fixture(root,raw=None,*,name=REVIEWED_CONDUIT_CLEANUP_PATH):
 # One reviewed test fixture; no suffix/directory or runtime source exception.
 import project_description_admission_delta as current
 from check_recovery_file_parent_policy import read_native_driver_checked
 from check_completion import strict_object
 def need(value):
  if not value:raise ValueError('unreviewed conduit cleanup fixture source')
 def pin(value):return {'bytes':len(value),'sha256':hashlib.sha256(value).hexdigest()}
 need(name in REVIEWED_CLEANUP_FIXTURE_PINS)
 root=Path(root);current.assert_current_recipe(root)
 actual=read_native_driver_checked(root/name)
 if raw is None:raw=actual
 need(type(raw)is bytes and raw==actual)
 git=lambda revision:subprocess.check_output(['/usr/bin/git','--no-replace-objects','-C',str(root),'show',revision+':'+name])
 need(raw==git(current.TARGET))
 legacy=git('20b138b4cd9a2cf61522613b4a8e5e21eca7341b')
 need(legacy==git('7a9c45c68a3632b7163071a9668c75b3c85c1491'))
 before=b'$notice_history=false;'
 after=b'$notice_history=false;$task_browser=false;'
 need(legacy.count(before)==1 and raw==legacy.replace(before,after,1))
 need(pin(legacy)==REVIEWED_CLEANUP_FIXTURE_PINS[name]['baseline']and pin(raw)==REVIEWED_CLEANUP_FIXTURE_PINS[name]['current'])
 registry_path='support/governance/source-operation/registry-v1.json'
 registry_raw=current.description.checked_bytes(root/registry_path);current._exact(registry_raw,current.CURRENT_METADATA[registry_path])
 registry=json.loads(registry_raw,object_pairs_hook=strict_object)
 need(registry['schema']=='source-operation-registry-v1'and registry['source_revision']=='20b138b4cd9a2cf61522613b4a8e5e21eca7341b'and registry['source_tree']=='74ca6114980547fceb27aedf3a2464a4518fcc91')
 main_registry=json.loads(subprocess.check_output(['/usr/bin/git','--no-replace-objects','-C',str(root),'show','7a9c45c68a3632b7163071a9668c75b3c85c1491:'+registry_path]),object_pairs_hook=strict_object)
 assert_reviewed_registry_baselines(registry['entries'],main_registry['entries'],actual20b_appended_baselines(root))
 need(name not in current.CURRENT_METADATA)
 assert_reviewed_conduit_cleanup_role(registry,legacy,raw,name=name)
 current.assert_current_recipe(root)
 return name

def phase(which):
 text=(ATOMIC if which=='atomic'else FOCUSED).read_text()
 if which=='atomic':text=text.split('# BEGIN isolated OAuth access-token SQL8',1)[1]
 else:text=text.split('      - name: Run only actual native OAuth',1)[1]
 return textwrap.dedent(text.split('        run: |\n',1)[1].split('      - uses:',1)[0])
from contextlib import contextmanager
@contextmanager
def _workflow_owner(operation=None):
 from task_inverse_test_api_v2 import owner
 import source_operation_snapshot as source
 if operation is None:
  with owner(ROOT)as actual:
   source.require_task_operation(actual,ROOT);yield actual
 else:
  source.require_task_operation(operation,ROOT);yield operation
def historical_atomic_source(path='.github/workflows/atomic-feature-regressions.yml',raw=None,*,_operation=None):
 with _workflow_owner(_operation)as operation:
  # Test-only exact current Atomic -> actual20b view; runtime readers stay current.
  current=operation._modules['project_description_admission_delta']
  current.assert_current_recipe(ROOT)
  producer='scripts/governance/check_recovery_oauth_code_producer_v1.py'
  if path!='.github/workflows/atomic-feature-regressions.yml' or path not in current.CURRENT_METADATA:
   raise ValueError('unreviewed Atomic historical source role')
  if Path(code_gate.__file__).resolve()!=ROOT/producer:raise ValueError('unreviewed current producer source role')
  if (ROOT/producer).stat().st_mode&0o7777!=0o644:raise ValueError('unknown current producer mode')
  producer_raw=current.description.checked_bytes(ROOT/producer)
  registry_path='support/governance/source-operation/registry-v1.json';registry_raw=current.description.checked_bytes(ROOT/registry_path);registry_pin=current.CURRENT_METADATA[registry_path]
  if len(registry_raw)!=registry_pin['bytes'] or hashlib.sha256(registry_raw).hexdigest()!=registry_pin['sha256']:raise ValueError('unknown current source registry')
  registry=json.loads(registry_raw);pin=registry['successor_entries'].get(producer,{}).get('current',registry['entries'].get(producer))
  if type(pin)is not dict:raise ValueError('unreviewed current producer source role')
  old_producer=subprocess.check_output(['/usr/bin/git','--no-replace-objects','-C',str(ROOT),'show','20b138b4cd9a2cf61522613b4a8e5e21eca7341b:'+producer])
  if producer_raw!=old_producer:raise ValueError('unknown baseline producer bytes')
  if len(producer_raw)!=pin['bytes'] or hashlib.sha256(producer_raw).hexdigest()!=pin['sha256']:raise ValueError('unknown current producer bytes')
  if (ROOT/path).stat().st_mode&0o7777!=0o644:raise ValueError('unknown current Atomic source mode')
  physical=operation._task_contexts[ROOT].current(path)
  if raw is not None and(type(raw)is not bytes or raw!=physical):raise ValueError('unknown current Atomic source bytes')
  actual=current.description.checked_bytes(ROOT/path)
  raw=actual
  if type(raw)is not bytes or raw!=actual:raise ValueError('unknown current Atomic source bytes')
  prior=current._normalize_metadata(path,raw)
  expected=subprocess.check_output(['/usr/bin/git','--no-replace-objects','-C',str(ROOT),'show','20b138b4cd9a2cf61522613b4a8e5e21eca7341b:'+path])
  if prior!=expected:raise ValueError('unknown Atomic historical stage')
  return prior.decode('utf-8')
def reviewed_pair_value(raw):
 # Closed test-only continuation, not a source issuer or runtime authorization.
 if type(raw)is not bytes:raise ValueError('unreviewed pair bytes')
 def unique(pairs):
  out={}
  for key,value in pairs:
   if key in out:raise ValueError('duplicate pair field')
   out[key]=value
  return out
 value=json.loads(raw,object_pairs_hook=unique)
 expected={'schemaVersion':1,'revision':'16318f87a017f82c28f3011b362364cf24b73ef8','release':None,'scope':'unreleased-source-only-test-pair'}
 if value!=expected or type(value.get('schemaVersion'))is not int:raise ValueError('unreviewed pair continuation')

def reviewed_pair_parent(path,raw,*,_operation):
 if path!='tests/atomic/paired-gorge.json':raise ValueError('unreviewed pair role')
 with _workflow_owner(_operation)as operation:
  context=operation._task_contexts[ROOT]
  if type(raw)is not bytes or raw!=context.current(path)or raw!=(ROOT/path).read_bytes():raise ValueError('unknown current pair bytes')
  reviewed_pair_value(raw)
  return context.parent(path)

class OAuthCI(unittest.TestCase):
 def test_current_Atomic_history_refuses_unknown_names_bytes_and_producer_role(self):
     with _workflow_owner() as operation:
         from unittest.mock import patch
         path = '.github/workflows/atomic-feature-regressions.yml'
         raw = (ROOT / path).read_bytes()
         old = subprocess.check_output(['/usr/bin/git', '--no-replace-objects', '-C', str(ROOT), 'show', '20b138b4cd9a2cf61522613b4a8e5e21eca7341b:' + path])
         self.assertEqual(historical_atomic_source(_operation=operation).encode(), old)
         for (name, body) in [('.github/workflows/unreviewed.yml', raw), (path, raw + b'\n# unknown'), (path, raw.decode())]:
             with self.subTest(name=name), self.assertRaises(ValueError):
                 historical_atomic_source(name, body, _operation=operation)
         if raw != old:
             with self.assertRaises(ValueError):
                 historical_atomic_source(path, old, _operation=operation)
         with patch.object(code_gate, '__file__', str(ROOT / 'scripts/governance/unreviewed.py')):
             with self.assertRaises(ValueError):
                 historical_atomic_source(_operation=operation)
 def test_existing_workflows_and_real_File_builder_are_unchanged(self):
     with _workflow_owner() as operation:
         for name in ['.github/workflows/atomic-feature-regressions.yml', '.github/workflows/oauth-access-producer-focused.yml', '.github/workflows/conduit-producer-focused.yml', 'tests/atomic/build_directory_file.py', 'tests/atomic/build_gorge.py', 'tests/atomic/paired-gorge.json']:
             actual = historical_atomic_source(_operation=operation).encode() if name == '.github/workflows/atomic-feature-regressions.yml' else operation._task_contexts[ROOT].parent(name) if name.startswith('.github/workflows/') else reviewed_pair_parent(name,(ROOT/name).read_bytes(),_operation=operation) if name=='tests/atomic/paired-gorge.json' else (ROOT / name).read_bytes()
             self.assertEqual(actual, subprocess.check_output(['git', '-C', str(ROOT), 'show', '060ac7f2b631cc5964f28cd783082dd6e2fb1565:' + name]))
 def test_reviewed_pair_continuation_is_closed_and_retains_builder_guards(self):
  with _workflow_owner()as operation:
   path='tests/atomic/paired-gorge.json';raw=(ROOT/path).read_bytes()
   self.assertEqual(reviewed_pair_parent(path,raw,_operation=operation),operation._task_contexts[ROOT].parent(path))
   for name,body in [('tests/atomic/build_directory_file.py',raw),('tests/atomic/build_gorge.py',raw),('.github/workflows/atomic-feature-regressions.yml',raw),(path,raw+b'\n'),(path,raw.decode())]:
    with self.subTest(name=name),self.assertRaises(ValueError):reviewed_pair_parent(name,body,_operation=operation)
 def test_reviewed_pair_semantics_refuse_unapproved_revision_or_release(self):
  value={'schemaVersion':1,'revision':'16318f87a017f82c28f3011b362364cf24b73ef8','release':None,'scope':'unreleased-source-only-test-pair'}
  reviewed_pair_value(json.dumps(value).encode())
  for key,bad in [('schemaVersion',True),('revision','83351b0e7eba38e50ff076ba6763ca68ebc57e1b'),('revision','a'*40),('release','v1'),('scope','production')]:
   changed=dict(value);changed[key]=bad
   with self.subTest(key=key),self.assertRaises(ValueError):reviewed_pair_value(json.dumps(changed).encode())
  with self.assertRaises(ValueError):reviewed_pair_value(b'{"schemaVersion":1,"schemaVersion":1}')
 def test_actual_all_new_Bash_blocks_syntax_and_owned_artifact_conditions(self):
  for p in [FOCUSED]:
   s=p.read_text();blocks=re.findall(r'        run: \|\n((?:(?:          .*|)\n)*)',s)
   for block in blocks:
    r=subprocess.run(['bash','-n'],input=textwrap.dedent(block),capture_output=True,text=True);self.assertEqual(r.returncode,0,r.stderr)
  self.assertIn('if: success()',FOCUSED.read_text());self.assertNotIn('if: always()',FOCUSED.read_text());self.assertIn("failure() && steps.oauth-code-owner.outputs.diagnostic_owned == 'true'",FOCUSED.read_text())
 def test_path_scoped_readonly_job_exact_File_builder_and_real_phase(self):
   import yaml
   wf=yaml.safe_load(FOCUSED.read_text());events=wf.get('on',wf.get(True));self.assertEqual(set(events),{'workflow_call','workflow_dispatch'});self.assertEqual(wf['permissions'],{'contents':'read'})
   paths=_full_trigger_contract(FOCUSED.read_bytes(),'.github/workflows/oauth-code-producer-focused.yml')
   for name in ['.github/workflows/oauth-code-producer-focused.yml','tests/atomic/build_directory_file.py']:self.assertIn(name,paths)
   from task_ci_workflow_test_api_v2 import workflow_data
   view=workflow_data(ROOT,'.github/workflows/oauth-code-producer-focused.yml',FOCUSED.read_bytes())
   parent=yaml.safe_load(view['parent'])
   current_job=wf['jobs']['oauth-code-owner'];current_text=FOCUSED.read_text()
   self.assertEqual({k:v for k,v in wf.items()if k not in ('jobs','on',True,'concurrency')},{k:v for k,v in parent.items()if k not in ('jobs','on',True,'concurrency')})
   activation={'name':'Activate the exact PHP 8.5.13 CLI for source qualification','run':'bash scripts/ci/setup-php-8.5.13.sh'}
   setup,=[i for i,step in enumerate(current_job['steps']) if step.get('uses','').startswith('shivammathur/setup-php@')]
   self.assertEqual(current_job['steps'][setup+1],activation)
   expected=list(parent['jobs']['oauth-code-owner']['steps'])
   prior_setup,=[i for i,step in enumerate(expected) if step.get('uses','').startswith('shivammathur/setup-php@')]
   expected.insert(prior_setup+1,activation)
   self.assertEqual([step.get('name')for step in current_job['steps']if step.get('name')not in ('Bind external event head and isolated PUBLIC verification home','Require exact full-tier caller checkpoint')],[step.get('name')for step in expected])
   self.assertEqual(current_job['services']['mysql']['image'],'mysql:8.4.13@sha256:a0225d1ea6631c8bc2385dc4c2faba17bbf1834ecf369e1659a9a382bd8d5dd7')
   for required in ('run_task_directory_native_v2.py','--role oauth-code','check_oauth_code_task_schema_receipt_v2.py','probe_oauth_code_task_mysql84.php before','probe_oauth_code_task_mysql84.php after','--expected-checkpoint "$EXPECTED_SOURCE_CHECKPOINT"',"module['build_file'](",'tests/atomic/build_directory_file.py','project_oauth_code_failure.py'):self.assertIn(required,current_text)
   for prohibited in ('secrets.','workflow_run:','docker push',"module['build']("):self.assertNotIn(prohibited,current_text)
   job=parent['jobs']['oauth-code-owner'];self.assertEqual(job['services']['mysql']['image'],'mysql:8.0');text=view['parent'].decode();self.assertIn("module['build_file'](",text);self.assertNotIn("module['build'](",text);self.assertIn('tests/atomic/build_directory_file.py',text);self.assertIn('--oauth-code-producer-owner',text);self.assertIn('check_recovery_oauth_code_producer_v1.py',text);self.assertIn('project_oauth_code_failure.py',text);self.assertNotIn('secrets.',text);self.assertNotIn('workflow_run:',text);self.assertNotIn('docker push',text)
 def test_exact_named_workflow_and_unrelated_bytes_refuse(self):
   from task_inverse_test_api_v2 import owner
   with owner(ROOT)as operation:
    ci=operation._modules['recovery_oauth_code_ci_delta']
    from task_ci_workflow_test_api_v2 import workflow_data_in_operation
    physical=FOCUSED.read_bytes();proof=workflow_data_in_operation(operation,ROOT,[ci.WORKFLOW],{ci.WORKFLOW:physical});self.assertEqual(physical,proof['workflows'][ci.WORKFLOW]['current']);self.assertFalse(proof['source_operation_exit_verified'])
    raw=operation._task_contexts[ROOT].parent(ci.WORKFLOW);ci.assert_workflow(ci.WORKFLOW,raw)
    for path,data in [(ci.WORKFLOW,raw+b'\n# unknown edit'),('.github/workflows/unreviewed.yml',raw)]:
     with self.assertRaises(ValueError):ci.assert_workflow(path,data)
    for path in ci.SOURCE_INPUTS:
     raw=operation._task_contexts[ROOT].parent(path);self.assertEqual(__import__('hashlib').sha256(ci.reduce_if_selected(path,raw)).hexdigest(),ci.BASE_PINS[path])
     with self.assertRaises(ValueError):ci.reduce_if_selected(path,raw+b'#unknown')
    for name,candidate in [(ci.WORKFLOW,physical+b'\n# unknown current edit'),('.github/workflows/unreviewed.yml',physical)]:
     with self.assertRaises(ValueError):
      workflow_data_in_operation(operation,ROOT,[name],{name:candidate})
 def test_current_committed_N01_source_revision_and_app_payload_are_real(self):
   from task_inverse_test_api_v2 import owner
   with owner(ROOT)as operation:
    import source_operation_snapshot as source
    source.require_task_operation(operation,ROOT)
    context=operation._task_contexts[ROOT]
    def reviewed_policy_fixture(root,name,raw=None):
     # These are two reviewed isolated fixtures, not a general source exception.
     current=operation._modules['project_description_admission_delta']
     def need(value):
      if not value:raise ValueError('unreviewed native policy fixture source')
     def pin(value):return {'bytes':len(value),'sha256':hashlib.sha256(value).hexdigest()}
     need(name in REVIEWED_POLICY_FIXTURES)
     current.assert_current_recipe(root)
     path=root/name
     need(not path.is_symlink()and path.stat().st_mode&0o7777==0o644)
     actual=context.current(str(path.relative_to(ROOT)))
     if raw is None:raw=actual
     need(type(raw)is bytes and raw==actual)
     git=lambda revision:subprocess.check_output(['/usr/bin/git','--no-replace-objects','-C',str(root),'show',revision+':'+name])
     need(raw==git(current.TARGET))
     driver='support/governance/native-organization/test-native-organization-mysql.php'
     admitted_prior=None
     if name==driver:
      # Keep the exact reviewed pre-N11 39959/3ae fixture as immutable evidence.
      need(pin(git('7a9c45c68a3632b7163071a9668c75b3c85c1491'))==REVIEWED_POLICY_FIXTURES[name])
      # This existing reader captures actual FD0644 bytes, validates current m/R
      # source roles, then returns only the exact whole actual20b 12f PHP source.
      # The genuine typed parent projection keeps the same raw registry/current
      # pin checks below, then uses the captured CURRENT metadata normalizer.
      from check_recovery_file_parent_policy import _native_driver_prior
      admitted_prior=_native_driver_prior(current._normalize_metadata(name,raw))
     else:
      need(pin(raw)==REVIEWED_POLICY_FIXTURES[name])
     legacy=git('b93916d8a2beb4a9ab28ea1769692c0839cfc60b')
     need(legacy==git('060ac7f2b631cc5964f28cd783082dd6e2fb1565'))
     if name==driver:need(admitted_prior==legacy)
     registry=json.loads(context.current('support/governance/source-operation/registry-v1.json'))
     need(registry['entries'][name]==pin(legacy))
     need(registry['successor_entries'][name]=={'baseline':pin(legacy),'current':pin(raw)})
     if name in current.CURRENT_METADATA:
      need(current._normalize_metadata(name,raw)==legacy)
     return legacy
    def reviewed_media_client_fixture(root,name,raw=None):
     # Test-only closed two-path role proof. Not a filename suffix/directory exception.
     current=operation._modules['project_description_admission_delta']
     from check_recovery_file_parent_policy import read_native_driver_checked
     from check_completion import strict_object
     def need(value):
      if not value:raise ValueError('unreviewed media client source role')
     def pin(value):return {'bytes':len(value),'sha256':hashlib.sha256(value).hexdigest()}
     need(name in REVIEWED_MEDIA_CLIENT_PATHS)
     root=Path(root);current.assert_current_recipe(root)
     actual=read_native_driver_checked(root/name)
     if raw is None:raw=actual
     need(type(raw)is bytes and raw==actual)
     git=lambda revision:subprocess.check_output(['/usr/bin/git','--no-replace-objects','-C',str(root),'show',revision+':'+name])
     need(raw==git(current.TARGET))
     legacy=git('20b138b4cd9a2cf61522613b4a8e5e21eca7341b')
     need(legacy==git('7a9c45c68a3632b7163071a9668c75b3c85c1491'))
     registry_path='support/governance/source-operation/registry-v1.json'
     registry_raw=context.current(registry_path)
     current._exact(registry_raw,current.CURRENT_METADATA[registry_path])
     registry=json.loads(registry_raw,object_pairs_hook=strict_object)
     need(registry['schema']=='source-operation-registry-v1'and registry['source_revision']=='20b138b4cd9a2cf61522613b4a8e5e21eca7341b'and registry['source_tree']=='74ca6114980547fceb27aedf3a2464a4518fcc91')
     need(name not in current.CURRENT_METADATA)
     main_registry_raw=subprocess.check_output(['/usr/bin/git','--no-replace-objects','-C',str(root),'show','7a9c45c68a3632b7163071a9668c75b3c85c1491:'+registry_path])
     main_registry=json.loads(main_registry_raw,object_pairs_hook=strict_object)
     assert_reviewed_registry_baselines(registry['entries'],main_registry['entries'],actual20b_appended_baselines(root))
     need(registry['entries'][name]==pin(legacy))
     need(registry['successor_entries'][name]=={'baseline':pin(legacy),'current':pin(raw)})
     current.assert_current_recipe(root)
     return name
    def reviewed_conduit_cleanup_fixture(root,raw=None,*,name=REVIEWED_CONDUIT_CLEANUP_PATH):
     # One reviewed test fixture; no suffix/directory or runtime source exception.
     current=operation._modules['project_description_admission_delta']
     from check_recovery_file_parent_policy import read_native_driver_checked
     from check_completion import strict_object
     def need(value):
      if not value:raise ValueError('unreviewed conduit cleanup fixture source')
     def pin(value):return {'bytes':len(value),'sha256':hashlib.sha256(value).hexdigest()}
     need(name in REVIEWED_CLEANUP_FIXTURE_PINS)
     root=Path(root);current.assert_current_recipe(root)
     actual=read_native_driver_checked(root/name)
     if raw is None:raw=actual
     need(type(raw)is bytes and raw==actual)
     git=lambda revision:subprocess.check_output(['/usr/bin/git','--no-replace-objects','-C',str(root),'show',revision+':'+name])
     need(raw==git(current.TARGET))
     legacy=git('20b138b4cd9a2cf61522613b4a8e5e21eca7341b')
     need(legacy==git('7a9c45c68a3632b7163071a9668c75b3c85c1491'))
     before=b'$notice_history=false;'
     after=b'$notice_history=false;$task_browser=false;'
     need(legacy.count(before)==1 and raw==legacy.replace(before,after,1))
     need(pin(legacy)==REVIEWED_CLEANUP_FIXTURE_PINS[name]['baseline']and pin(raw)==REVIEWED_CLEANUP_FIXTURE_PINS[name]['current'])
     registry_path='support/governance/source-operation/registry-v1.json'
     registry_raw=context.current(registry_path);current._exact(registry_raw,current.CURRENT_METADATA[registry_path])
     registry=json.loads(registry_raw,object_pairs_hook=strict_object)
     need(registry['schema']=='source-operation-registry-v1'and registry['source_revision']=='20b138b4cd9a2cf61522613b4a8e5e21eca7341b'and registry['source_tree']=='74ca6114980547fceb27aedf3a2464a4518fcc91')
     main_registry=json.loads(subprocess.check_output(['/usr/bin/git','--no-replace-objects','-C',str(root),'show','7a9c45c68a3632b7163071a9668c75b3c85c1491:'+registry_path]),object_pairs_hook=strict_object)
     assert_reviewed_registry_baselines(registry['entries'],main_registry['entries'],actual20b_appended_baselines(root))
     need(name not in current.CURRENT_METADATA)
     assert_reviewed_conduit_cleanup_role(registry,legacy,raw,name=name)
     current.assert_current_recipe(root)
     return name
    import check_directory_transports_v1 as gate
    import check_directory_transports_task_source_v2 as current_gate
    revision=subprocess.check_output(['git','-C',str(ROOT),'rev-parse','HEAD']).decode().strip()
    self.assertEqual(revision,operation._task_expected_checkpoint)
    proof=current_gate.verify_in_operation(operation,ROOT)
    self.assertEqual(proof['schema'],'native-directory-transports-Task-source-v2')
    self.assertTrue(proof['original76_pins_verified_against_exact_parent_projection'])
    self.assertFalse(proof['runtime_SQL_or_business_qualified'])
    manifest=json.loads((ROOT/gate.MANIFEST).read_bytes())
    for name,pin in manifest['pins'].items():
     raw=context.parent(name);self.assertEqual(len(raw),pin['bytes']);self.assertEqual(hashlib.sha256(raw).hexdigest(),pin['sha256'])
    changed=subprocess.check_output(['git','-C',str(ROOT),'diff','--name-only','060ac7f2b631cc5964f28cd783082dd6e2fb1565','--','src','resources','support/governance']).decode().splitlines()
    # Current additions are a closed literal set, each exact source reviewed.
    # Existing count/partial changes still independently invert to signed71.
    partial=operation._modules['recovery_partial_current_schema_delta']
    authorization_delta=operation._modules['recovery_oauth_authorization_source_delta']
    lifecycle_delta=operation._modules['recovery_oauth_client_lifecycle_delta']
    approved={'support/governance/media-session-ci/project.py', 'support/governance/media-session-ci/test_ci.py', 'support/governance/media-session-docker/snapshot.py', 'support/governance/recovery/partial-composition-focused.php', 'support/governance/recovery/restore-review-cases.php', 'support/governance/media-session-docker/README.md'}
    authorization_runtime={'src/applications/oauthserver/storage/PhabricatorOAuthClientAuthorization.php': '68ba2b0145c25e53206f24b565260d7d3e93b2b232f7e9382f4b720bedc4a4c3', 'src/infrastructure/governance/recovery/PhorgeRecoveryConduitProducerFence.php': 'cd1b0ad05eafa48e79f50cde12ec982dd59f5374f63f10a7c36e52da30ab5a3c', 'src/infrastructure/governance/recovery/PhorgeRecoveryRestoreAssessment.php': '05aa84847028b1b67259bade9375d914f409921d9bed514296546e48e0e2559f', 'src/infrastructure/governance/recovery/PhorgeRecoveryRestoreRequest.php': '007182650c08344038520978d00256bf6e734bad741d9c5d094f9238418b2e03', 'src/infrastructure/governance/recovery/PhorgeRecoveryRestoreService.php': 'bfcb50198a53b6a4757dcb5997c4958bb45e667ff3567fef10ac94682f5a69a8', 'src/infrastructure/governance/recovery/PhorgeRecoverySessionProducerFence.php': '356bf32dbc89499e40f5fe7e90d8f9d63e63e041398ca1830ccb7ca363bc4bc9', 'support/governance/native-organization/oauth-authorization-worker.php': '49ec8d298d46b0df0aae255e9fbd8a77d78a3188ab59e472c328a0027ea17b97', 'support/governance/native-organization/oauth-authorization-workers.php': 'eec44271b5b7a0e8ff164eea301c0a7da2ca760e30d82a28a10df4ab8bbda737', 'support/governance/native-organization/test-oauth-authorization-owner-mysql.php': '32265fb84af9aa6d9669fcba01bb0434401265f5f424d1d708cccc313291cc46', 'support/governance/recovery/assessment-credential-cases.php': '29bcbe84e7bc30bcecd395d635b059f1061677045652de1ec8117fd74ef1b72f', 'support/governance/recovery/oauth-authorization-cases.php': '72224fcb69389313b7979d379d411fc06d32175322f662f350f8481aaacfd992', 'support/governance/recovery/oauth-authorization-diagnostic.php': '0cfb73c1551c0745ed8f680a0737ea1948a3d7d68c672bdbb41c12d18b6ddf7b', 'support/governance/recovery/oauth-authorization-focused.php': '64bf17a51532e8c5e8421aa0c5e5d94bcec637819645e33123bcfddaa84e2d75', 'support/governance/recovery/oauth-authorization-producer.php': 'f523b78b9f9682b9d751aab96d7a4fbc9aa2a6595ec10933902416fbc83d90fe', 'support/governance/recovery/tests/assessment-oauth-authorization-owner-host.php': 'f66e1c0b385859bb908bfa58f3494d9773a7622a68b11cd2ccd8bec89656fc0a'}
    n05_delta=operation._modules['project_description_admission_delta']
    n05_delta.assert_production_cohort(ROOT)
    from task_historical_views_test_api_v2 import retired_source_DATA
    retired={row['path'] for row in json.loads(context.current('docs/operations/retirement/wiki.json'))['removed_files'] if row['path'].startswith(('src/','resources/','support/governance/'))}
    self.assertTrue(retired<=set(changed))
    for name in retired:
     self.assertEqual(retired_source_DATA(context,name),subprocess.check_output(['git','--no-replace-objects','-C',str(ROOT),'show','060ac7f2b631cc5964f28cd783082dd6e2fb1565:'+name]))
    changed=set(changed)-retired
    changed,_=operation.historical_task_inputs(ROOT,'060ac7f2b631cc5964f28cd783082dd6e2fb1565',changed,{name:context.current(name)for name in changed})
    inherited_media={'support/governance/media-session-docker/README.md','support/governance/media-session-docker/snapshot.py','support/governance/media-session-ci/test_ci.py','support/governance/media-session-ci/project.py'}
    self.assertTrue(inherited_media<=approved)
    # These four fixtures changed in the already admitted CoreA recipe. Prove
    # their exact Task predecessor instead of treating the old pre-CoreA
    # reducer's no-op as an inverse to the unrelated OAuth baseline.
    for name in inherited_media:
     self.assertEqual(context.parent(name),subprocess.check_output(['git','--no-replace-objects','-C',str(ROOT),'show','5903d98b14926401f0be49cb0a9d6168026a2642:'+name]))
    lifecycle_paths={p for p in lifecycle_delta.SOURCE_INPUTS if p.startswith(('src/','resources/','support/governance/'))}|set(lifecycle_delta.SOURCE_ADDITIONS)
    for name in REVIEWED_POLICY_FIXTURES:reviewed_policy_fixture(ROOT,name)
    from test_project_description_source_inverse_task_v2 import reviewed_i18n_sources
    i18n=reviewed_i18n_sources(ROOT)
    media_clients={reviewed_media_client_fixture(ROOT,name)for name in REVIEWED_MEDIA_CLIENT_PATHS}
    self.assertEqual(set(changed),approved|set(authorization_runtime)|lifecycle_paths|set(REVIEWED_POLICY_FIXTURES)|set(i18n)|media_clients|{reviewed_conduit_cleanup_fixture(ROOT,name=name)for name in REVIEWED_CLEANUP_FIXTURE_PINS})
    lifecycle_reader=n05_delta.native_c4_reader(ROOT,operation._read_task_parent_producer)
    for name in lifecycle_paths:
     actual=context.current(name)
     self.assertEqual(actual,subprocess.check_output(['git','--no-replace-objects','-C',str(ROOT),'show','HEAD:'+name]))
     raw=context.parent(name)
     if name in lifecycle_delta.SOURCE_ADDITIONS:self.assertEqual(hashlib.sha256(raw).hexdigest(),lifecycle_delta.SOURCE_ADDITIONS[name])
     else:self.assertEqual(lifecycle_delta.reduce_current(name,lifecycle_reader(ROOT/name)),subprocess.check_output(['git','--no-replace-objects','-C',str(ROOT),'show','4c2245300dc1d78d042b95190dd537eb6b1f9861:'+name]))
    for name,pin in authorization_runtime.items():
     actual=context.current(name);raw=context.parent(name);self.assertEqual(hashlib.sha256(lifecycle_delta.reduce_if_selected(name,raw)).hexdigest(),pin)
     self.assertEqual(actual,subprocess.check_output(['git','-C',str(ROOT),'show','HEAD:'+name]))
     if name in authorization_delta.SOURCE_INPUTS:
      self.assertEqual(authorization_delta.reduce_current(name,raw),subprocess.check_output(['git','-C',str(ROOT),'show','0436e865b8431b9f064fe7b8a92dcad5e6623997:'+name]))
    for name in approved:
     fixed=subprocess.check_output(['git','-C',str(ROOT),'show','71c1338ea01116f6118f4ac3bd7aea024ed762f9:'+name])
     # CURRENT bytes remain physically bound; historical reduction accepts only
     # authenticated parent DATA supplied by this live source operation.
     self.assertEqual((ROOT/name).read_bytes(),context.current(name))
     self.assertEqual(partial.reduce_if_selected(name,context.parent(name)),fixed)
     committed=subprocess.check_output(['git','-C',str(ROOT),'show','HEAD:'+name])
     if committed!=(ROOT/name).read_bytes():
      self.assertEqual(revision,'d95b3bd2253afb6fdce615f4041920bdce5df625')
      self.assertEqual(subprocess.check_output(['git','--no-replace-objects','-C',str(ROOT),'rev-parse','HEAD^{tree}']).decode().strip(),'4af5ae154be5b9fd01565762edbb712450c41c34')
      from n05_r3_historical_test_view import historical_D95_media_recipe_source
      old=historical_D95_media_recipe_source(name,committed)
     else:old=partial.reduce_if_selected(name,context.parent(name))
     self.assertEqual(old,fixed)
   from test_project_description_source_inverse_task_v2 import assert_reviewed_i18n_drift_controls
   assert_reviewed_i18n_drift_controls(self)
 def test_reviewed_policy_fixture_source_set_refuses_unknown_bytes_and_roles(self):
   from task_inverse_test_api_v2 import owner
   with owner(ROOT)as operation:
    import source_operation_snapshot as source
    source.require_task_operation(operation,ROOT)
    context=operation._task_contexts[ROOT]
    def reviewed_policy_fixture(root,name,raw=None):
     # These are two reviewed isolated fixtures, not a general source exception.
     current=operation._modules['project_description_admission_delta']
     def need(value):
      if not value:raise ValueError('unreviewed native policy fixture source')
     def pin(value):return {'bytes':len(value),'sha256':hashlib.sha256(value).hexdigest()}
     need(name in REVIEWED_POLICY_FIXTURES)
     current.assert_current_recipe(root)
     path=root/name
     need(not path.is_symlink()and path.stat().st_mode&0o7777==0o644)
     actual=context.current(str(path.relative_to(ROOT)))
     if raw is None:raw=actual
     need(type(raw)is bytes and raw==actual)
     git=lambda revision:subprocess.check_output(['/usr/bin/git','--no-replace-objects','-C',str(root),'show',revision+':'+name])
     need(raw==git(current.TARGET))
     driver='support/governance/native-organization/test-native-organization-mysql.php'
     admitted_prior=None
     if name==driver:
      # Keep the exact reviewed pre-N11 39959/3ae fixture as immutable evidence.
      need(pin(git('7a9c45c68a3632b7163071a9668c75b3c85c1491'))==REVIEWED_POLICY_FIXTURES[name])
      # This existing reader captures actual FD0644 bytes, validates current m/R
      # source roles, then returns only the exact whole actual20b 12f PHP source.
      # The genuine typed parent projection keeps the same raw registry/current
      # pin checks below, then uses the captured CURRENT metadata normalizer.
      from check_recovery_file_parent_policy import _native_driver_prior
      admitted_prior=_native_driver_prior(current._normalize_metadata(name,raw))
     else:
      need(pin(raw)==REVIEWED_POLICY_FIXTURES[name])
     legacy=git('b93916d8a2beb4a9ab28ea1769692c0839cfc60b')
     need(legacy==git('060ac7f2b631cc5964f28cd783082dd6e2fb1565'))
     if name==driver:need(admitted_prior==legacy)
     registry=json.loads(context.current('support/governance/source-operation/registry-v1.json'))
     need(registry['entries'][name]==pin(legacy))
     need(registry['successor_entries'][name]=={'baseline':pin(legacy),'current':pin(raw)})
     if name in current.CURRENT_METADATA:
      need(current._normalize_metadata(name,raw)==legacy)
     return legacy
    def reviewed_media_client_fixture(root,name,raw=None):
     # Test-only closed two-path role proof. Not a filename suffix/directory exception.
     current=operation._modules['project_description_admission_delta']
     from check_recovery_file_parent_policy import read_native_driver_checked
     from check_completion import strict_object
     def need(value):
      if not value:raise ValueError('unreviewed media client source role')
     def pin(value):return {'bytes':len(value),'sha256':hashlib.sha256(value).hexdigest()}
     need(name in REVIEWED_MEDIA_CLIENT_PATHS)
     root=Path(root);current.assert_current_recipe(root)
     actual=read_native_driver_checked(root/name)
     if raw is None:raw=actual
     need(type(raw)is bytes and raw==actual)
     git=lambda revision:subprocess.check_output(['/usr/bin/git','--no-replace-objects','-C',str(root),'show',revision+':'+name])
     need(raw==git(current.TARGET))
     legacy=git('20b138b4cd9a2cf61522613b4a8e5e21eca7341b')
     need(legacy==git('7a9c45c68a3632b7163071a9668c75b3c85c1491'))
     registry_path='support/governance/source-operation/registry-v1.json'
     registry_raw=context.current(registry_path)
     current._exact(registry_raw,current.CURRENT_METADATA[registry_path])
     registry=json.loads(registry_raw,object_pairs_hook=strict_object)
     need(registry['schema']=='source-operation-registry-v1'and registry['source_revision']=='20b138b4cd9a2cf61522613b4a8e5e21eca7341b'and registry['source_tree']=='74ca6114980547fceb27aedf3a2464a4518fcc91')
     need(name not in current.CURRENT_METADATA)
     main_registry_raw=subprocess.check_output(['/usr/bin/git','--no-replace-objects','-C',str(root),'show','7a9c45c68a3632b7163071a9668c75b3c85c1491:'+registry_path])
     main_registry=json.loads(main_registry_raw,object_pairs_hook=strict_object)
     assert_reviewed_registry_baselines(registry['entries'],main_registry['entries'],actual20b_appended_baselines(root))
     need(registry['entries'][name]==pin(legacy))
     need(registry['successor_entries'][name]=={'baseline':pin(legacy),'current':pin(raw)})
     current.assert_current_recipe(root)
     return name
    def reviewed_conduit_cleanup_fixture(root,raw=None,*,name=REVIEWED_CONDUIT_CLEANUP_PATH):
     # One reviewed test fixture; no suffix/directory or runtime source exception.
     current=operation._modules['project_description_admission_delta']
     from check_recovery_file_parent_policy import read_native_driver_checked
     from check_completion import strict_object
     def need(value):
      if not value:raise ValueError('unreviewed conduit cleanup fixture source')
     def pin(value):return {'bytes':len(value),'sha256':hashlib.sha256(value).hexdigest()}
     need(name in REVIEWED_CLEANUP_FIXTURE_PINS)
     root=Path(root);current.assert_current_recipe(root)
     actual=read_native_driver_checked(root/name)
     if raw is None:raw=actual
     need(type(raw)is bytes and raw==actual)
     git=lambda revision:subprocess.check_output(['/usr/bin/git','--no-replace-objects','-C',str(root),'show',revision+':'+name])
     need(raw==git(current.TARGET))
     legacy=git('20b138b4cd9a2cf61522613b4a8e5e21eca7341b')
     need(legacy==git('7a9c45c68a3632b7163071a9668c75b3c85c1491'))
     before=b'$notice_history=false;'
     after=b'$notice_history=false;$task_browser=false;'
     need(legacy.count(before)==1 and raw==legacy.replace(before,after,1))
     need(pin(legacy)==REVIEWED_CLEANUP_FIXTURE_PINS[name]['baseline']and pin(raw)==REVIEWED_CLEANUP_FIXTURE_PINS[name]['current'])
     registry_path='support/governance/source-operation/registry-v1.json'
     registry_raw=context.current(registry_path);current._exact(registry_raw,current.CURRENT_METADATA[registry_path])
     registry=json.loads(registry_raw,object_pairs_hook=strict_object)
     need(registry['schema']=='source-operation-registry-v1'and registry['source_revision']=='20b138b4cd9a2cf61522613b4a8e5e21eca7341b'and registry['source_tree']=='74ca6114980547fceb27aedf3a2464a4518fcc91')
     main_registry=json.loads(subprocess.check_output(['/usr/bin/git','--no-replace-objects','-C',str(root),'show','7a9c45c68a3632b7163071a9668c75b3c85c1491:'+registry_path]),object_pairs_hook=strict_object)
     assert_reviewed_registry_baselines(registry['entries'],main_registry['entries'],actual20b_appended_baselines(root))
     need(name not in current.CURRENT_METADATA)
     assert_reviewed_conduit_cleanup_role(registry,legacy,raw,name=name)
     current.assert_current_recipe(root)
     return name
    for name in REVIEWED_POLICY_FIXTURES:
     raw=(ROOT/name).read_bytes()
     self.assertEqual(reviewed_policy_fixture(ROOT,name),subprocess.check_output(['git','-C',str(ROOT),'show','060ac7f2b631cc5964f28cd783082dd6e2fb1565:'+name]))
     for unknown in (raw+b'\n',b'',bytearray(raw)):
      with self.assertRaises(ValueError):reviewed_policy_fixture(ROOT,name,unknown)
    for name in ('support/governance/native-execution/unknown.php','../project-policy-negative-cases.php'):
     with self.assertRaises(ValueError):reviewed_policy_fixture(ROOT,name,b'')
    # Domain/byte tampering is tested against actual main450 and actual thirteen Git objects.
    main=json.loads(subprocess.check_output(['/usr/bin/git','--no-replace-objects','-C',str(ROOT),'show','7a9c45c68a3632b7163071a9668c75b3c85c1491:support/governance/source-operation/registry-v1.json']))['entries']
    actual13=actual20b_appended_baselines(ROOT);complete={**copy.deepcopy(main),**actual13}
    assert_reviewed_registry_baselines(complete,main,actual13)
    original_name=next(iter(main));added_name=next(iter(REVIEWED_REGISTRY_APPEND_PATHS))
    mutations=[]
    missing=copy.deepcopy(complete);missing.pop(added_name);mutations.append(missing)
    unknown=copy.deepcopy(complete);unknown['tests/governance/unreviewed.php']=dict(bytes=1,sha256='0'*64);mutations.append(unknown)
    for name in (original_name,added_name):
     changed=copy.deepcopy(complete);changed[name]['sha256']='0'*64;mutations.append(changed)
    for changed in mutations:
     with self.assertRaises(ValueError):assert_reviewed_registry_baselines(changed,main,actual13)
    for name in REVIEWED_MEDIA_CLIENT_PATHS:
     raw=(ROOT/name).read_bytes()
     self.assertEqual(reviewed_media_client_fixture(ROOT,name),name)
     other=next(path for path in REVIEWED_MEDIA_CLIENT_PATHS if path!=name)
     for unknown in (raw+b'\n// unknown',raw[:-1],b'',bytearray(raw),(ROOT/other).read_bytes()):
      with self.assertRaises(ValueError):reviewed_media_client_fixture(ROOT,name,unknown)
    for name in ('support/governance/native-organization/http-fixture/client/unknown.go','../main.go','support/governance/native-organization/test-native-organization-mysql.php'):
     with self.assertRaises(ValueError):reviewed_media_client_fixture(ROOT,name,b'')
    cleanup=(ROOT/REVIEWED_CONDUIT_CLEANUP_PATH).read_bytes()
    self.assertEqual(reviewed_conduit_cleanup_fixture(ROOT),REVIEWED_CONDUIT_CLEANUP_PATH)
    for unknown in (cleanup+b'unknown',cleanup[:-1],b'',bytearray(cleanup),(ROOT/next(iter(REVIEWED_MEDIA_CLIENT_PATHS))).read_bytes()):
     with self.assertRaises(ValueError):reviewed_conduit_cleanup_fixture(ROOT,unknown)
    for unknown_name in ('../conduit-driver-cleanup-host.php','support/governance/recovery/tests/unknown.php',next(iter(REVIEWED_MEDIA_CLIENT_PATHS))):
     with self.assertRaises(ValueError):reviewed_conduit_cleanup_fixture(ROOT,cleanup,name=unknown_name)
    from check_recovery_file_parent_policy import read_native_driver_checked
    with tempfile.TemporaryDirectory()as temporary:
     owned=Path(temporary).resolve()/'fixture.php';owned.write_bytes(cleanup);owned.chmod(0o644)
     self.assertEqual(read_native_driver_checked(owned),cleanup)
     owned.chmod(0o600)
     with self.assertRaises(ValueError):read_native_driver_checked(owned)
    registry=json.loads((ROOT/'support/governance/source-operation/registry-v1.json').read_bytes())
    legacy=subprocess.check_output(['/usr/bin/git','--no-replace-objects','-C',str(ROOT),'show','20b138b4cd9a2cf61522613b4a8e5e21eca7341b:'+REVIEWED_CONDUIT_CLEANUP_PATH])
    assert_reviewed_conduit_cleanup_role(registry,legacy,cleanup)
    for field in ('baseline','current'):
     altered=copy.deepcopy(registry);altered['successor_entries'][REVIEWED_CONDUIT_CLEANUP_PATH][field]['sha256']='0'*64
     with self.assertRaises(ValueError):assert_reviewed_conduit_cleanup_role(altered,legacy,cleanup)
    # Each newly admitted fixture must independently satisfy the same real roles.
    for name in sorted(REVIEWED_CLEANUP_FIXTURE_PINS):
     raw=(ROOT/name).read_bytes()
     self.assertEqual(reviewed_conduit_cleanup_fixture(ROOT,name=name),name)
     for unknown in (raw+b'unknown',raw[:-1],b'',bytearray(raw),cleanup if name!=REVIEWED_CONDUIT_CLEANUP_PATH else (ROOT/next(iter(REVIEWED_MEDIA_CLIENT_PATHS))).read_bytes()):
      with self.assertRaises(ValueError):reviewed_conduit_cleanup_fixture(ROOT,unknown,name=name)
     with tempfile.TemporaryDirectory()as temporary:
      owned=Path(temporary).resolve()/'fixture.php';owned.write_bytes(raw);owned.chmod(0o644)
      self.assertEqual(read_native_driver_checked(owned),raw)
      owned.chmod(0o600)
      with self.assertRaises(ValueError):read_native_driver_checked(owned)
     legacy=subprocess.check_output(['/usr/bin/git','--no-replace-objects','-C',str(ROOT),'show','20b138b4cd9a2cf61522613b4a8e5e21eca7341b:'+name])
     assert_reviewed_conduit_cleanup_role(registry,legacy,raw,name=name)
     for field in ('baseline','current'):
      altered=copy.deepcopy(registry);altered['successor_entries'][name][field]['sha256']='0'*64
      with self.assertRaises(ValueError):assert_reviewed_conduit_cleanup_role(altered,legacy,raw,name=name)
 def test_yaml_dependency_is_explicit_isolated_and_precedes_controls(self):
  import yaml
  steps=yaml.safe_load(FOCUSED.read_text())['jobs']['oauth-code-owner']['steps']
  def check(items):
   dependency=next(i for i,v in enumerate(items)if v.get('name')=='Provision isolated offline-control Python dependencies')
   controls=next(i for i,v in enumerate(items)if v.get('name')=='Offline focused phase, source and failure controls')
   self.assertLess(dependency,controls)
   body=items[dependency]['run']
   for required in ['python3 -m venv', '"$RUNNER_TEMP/oauth-code-control-python/bin/python" -m pip', "--only-binary=:all: 'PyYAML==6.0.3'", 'import yaml; assert yaml.__version__ == "6.0.3"', '>> "$GITHUB_PATH"']:self.assertIn(required,body)
  check(steps)
  for mutate in ['remove','late','unpin']:
   altered=copy.deepcopy(steps);i=next(i for i,v in enumerate(altered)if v.get('name')=='Provision isolated offline-control Python dependencies')
   if mutate=='remove':altered.pop(i)
   elif mutate=='late':altered.append(altered.pop(i))
   else:altered[i]['run']=altered[i]['run'].replace('PyYAML==6.0.3','PyYAML')
   with self.assertRaises((AssertionError,StopIteration)):check(altered)
 def test_code_only_PR_changes_schedule_job_and_unrelated_docs_do_not(self):
  import fnmatch,yaml
  wf=yaml.safe_load(FOCUSED.read_text());events=wf.get('on',wf.get(True));paths=_full_trigger_contract(FOCUSED.read_bytes(),'.github/workflows/oauth-code-producer-focused.yml')
  def schedules(files,patterns=paths):return any(fnmatch.fnmatchcase(name,pattern)for name in files for pattern in patterns)
  code_pattern='tests/governance/test_recovery_oauth_code_*.py';self.assertIn(code_pattern,paths)
  for name in ['test_recovery_oauth_code_source.py','test_recovery_oauth_code_ci.py','test_recovery_oauth_code_threads.py','test_recovery_oauth_code_result.py']:
   change='tests/governance/'+name;self.assertTrue((ROOT/change).is_file());self.assertTrue(schedules([change]));self.assertFalse(schedules([change],[p for p in paths if p!=code_pattern]))
  self.assertTrue(schedules(['tests/governance/test_recovery_oauth_access_source.py']))
  self.assertFalse(schedules(['src/infrastructure/governance/recovery/PhorgeRecoveryConduitProducerFence.php']))
  self.assertFalse(schedules(['docs/unrelated-guide.md']));self.assertFalse(schedules(['tests/governance/test_unrelated_ui.py']))
 def execute(self,which,mode,*,_workflow_view=None):
  if which=='focused':
   from task_ci_workflow_test_api_v2 import workflow_data
   from task_current_phase_shell_test_v2 import run_phase
   view=workflow_data(ROOT,'.github/workflows/oauth-code-producer-focused.yml')if _workflow_view is None else _workflow_view
   if view['source_operation_exit_verified']is not True:raise ValueError('unclosed_current_workflow_owner')
   return run_phase(ROOT,'oauth-code',mode,workflow_current=view['current'],revision=view['checkpoint'])
  with tempfile.TemporaryDirectory(dir=Path(tempfile.gettempdir()).resolve())as tmp:
   t=Path(tmp);bin=t/'tools';bin.mkdir();data=t/'runtime';data.mkdir();output=data/('governance-oauth-code-producer-owner'if which=='atomic'else'governance-oauth-code-focused');failure=data/('governance-oauth-code-producer-failure'if which=='atomic'else'oauth-code-focused-failure')
   if which=='focused':output.mkdir()
   if mode=='foreign-failure':failure.mkdir();(failure/'foreign').write_text('preserve')
   file=data/'gorge-file-storage'if which=='atomic'else data/'oauth-code-focused-binary/gorge-file-storage';file.parent.mkdir(exist_ok=True);file.write_bytes(b'File DATA only, never executed');file.chmod(0o700)
   for n in ['governance-batch-1/native.json','governance-native-organization/accepted.json']:(data/n).parent.mkdir(exist_ok=True);(data/n).write_text('{}')
   maps=t/'maps';maps.write_text(''.join(__import__('hashlib').sha256((ROOT/n).read_bytes()).hexdigest()+'  '+str(ROOT/n)+'\n'for n in ['src/__phutil_library_map__.php','support/runtime/src/__phutil_library_map__.php','support/runtime/manifest.json']))
   if which=='focused':shutil.copyfile(maps,output/'verified-maps.sha256')
   revision=subprocess.check_output(['git','-C',str(ROOT),'rev-parse','HEAD']).decode().strip();receipt=base_template.template();labels=sorted(code_gate.obligations());receipt.update(batch='native-oauth-code-producer-owner',scope='owned-native-oauth-code-producer-owner-no-permit',checks=labels,check_count=len(labels),native=code_gate.summary(revision),file_service_cleanup={'kind':'file','binary_sha256':__import__('hashlib').sha256(file.read_bytes()).hexdigest(),'process_stopped':True,'private_storage_removed':True},successful_owned_file_service_startups=1,worker_cleanup={'private_directories_removed':2,'owned_processes_stopped':0,'cleanup_failures':0,'private_directories_remaining':0,'live_processes_after_cleanup':0,'workers_registered':2})
   failed={'batch':'native-oauth-code-producer-owner','passed':False,'failure':{'stage':'focused-native-oauth-code-producer-owner','error_type':'RuntimeException','source_file':'oauth-code-producer.php','source_line':17,'message':'PRIVATE_TOKEN_PASSWORD_SQL','token':'PRIVATE_TOKEN_PASSWORD_SQL'}}
   raw=t/'native.json';raw.write_text(json.dumps(receipt if mode=='success'else failed))
   if mode=='stderr-only':raw.write_text('')
   early=json.dumps({'scope':'native-conduit-producer-failure-v1','passed':False,'stage':'focused-native-oauth-code-producer-owner','error_type':'RuntimeException','source_file':'oauth-code-cases.php','source_line':29,'password':'PRIVATE_TOKEN_PASSWORD_SQL'})
   php=shutil.which('php');py=shutil.which('python3')
   wrappers={'php':'if [[ " $* " == *" support/governance/native-organization/test-oauth-code-owner-mysql.php "* ]]; then cat '+shlex.quote(str(raw))+"; printf '%s\\n' "+shlex.quote(early if mode=='stderr-only'else'PRIVATE_TOKEN_PASSWORD_SQL')+" >&2; exit "+('0'if mode=='success'else'37')+'; fi\nexec '+shlex.quote(php)+' "$@"','python3':('if [[ "$2" == "scripts/governance/project_oauth_code_failure.py" ]]; then exit 41; fi\n'if mode=='projector-failure'else'')+'exec '+shlex.quote(py)+' "$@"'}
   if mode=='cat-failure':wrappers['cat']='exit 52'
   for n,body in wrappers.items():p=bin/n;p.write_text('#!/bin/bash\n'+body+'\n');p.chmod(0o700)
   marker=t/'github-output'
   if mode=='marker-failure':marker.mkdir()
   env={**os.environ,'PATH':str(bin)+':'+os.environ['PATH'],'RUNNER_TEMP':str(data),'GITHUB_SHA':revision,'GITHUB_OUTPUT':str(marker),'GORGE_TEST_MYSQL_PASSWORD':'synthetic-disposable-only'}
   body=phase(which).replace('/tmp/atomic-maps.sha256',str(maps));r=subprocess.run(['bash','-euo','pipefail','-c',body],cwd=ROOT,env=env,capture_output=True,text=True,timeout=15)
   accepted=(output/'accepted.json').exists();pending=(output/'accepted.pending.json').exists();safe=failure/'diagnostic.json';owned=marker.is_file()and'diagnostic_owned=true'in marker.read_text();result={'rc':r.returncode,'accepted':accepted,'pending':pending,'owned':owned,'safe':json.loads(safe.read_bytes())if safe.exists()else None,'stderr':r.stderr,'foreign':(failure/'foreign').read_text()if(failure/'foreign').exists()else None};return result
 def test_actual_phase_success_strict_consumer_and_pending_atomic_publication(self):
  from task_ci_workflow_test_api_v2 import workflow_data
  view=workflow_data(ROOT,'.github/workflows/oauth-code-producer-focused.yml')
  for which in ['focused']:
   d=self.execute(which,'success',_workflow_view=view);self.assertTrue(d['orchestration_only']);self.assertFalse(d['native_or_source_SQL_HMAC_qualified']);self.assertEqual(d['rc'],0,d['stderr']);self.assertTrue(d['accepted']);self.assertFalse(d['pending']or d['owned'])
 def test_actual_failure_projector_marker_cat_and_foreign_directory_preserve_native37(self):
  from task_ci_workflow_test_api_v2 import workflow_data
  view=workflow_data(ROOT,'.github/workflows/oauth-code-producer-focused.yml')
  for which in ['focused']:
   for mode in ['native-failure','projector-failure','marker-failure','cat-failure','foreign-failure','stderr-only']:
    d=self.execute(which,mode,_workflow_view=view);self.assertTrue(d['orchestration_only']);self.assertFalse(d['native_or_source_SQL_HMAC_qualified']);self.assertEqual(d['rc'],37,(which,mode,d));self.assertFalse(d['accepted']);self.assertNotIn('PRIVATE_TOKEN_PASSWORD_SQL',d['stderr'])
    if mode in ['projector-failure','marker-failure','foreign-failure']:self.assertFalse(d['owned'])
    if mode=='foreign-failure':self.assertEqual(d['foreign'],'preserve')
    if mode in ['native-failure','stderr-only']:self.assertEqual(d['safe']['scope'],'native-oauth-code-producer-failure-v1');self.assertTrue(d['owned'])
class SafeOAuthProjection(unittest.TestCase):
 def test_real_pinned_PHP_projection_drops_credentials_query_and_unknown_input(self):
  with tempfile.TemporaryDirectory(dir=Path(tempfile.gettempdir()).resolve())as tmp:
   p=Path(tmp)/'receipt';p.touch(mode=0o600)
   p.write_text(json.dumps({'batch':'native-oauth-code-producer-owner','passed':False,'failure':{'error_type':'RuntimeException','source_file':'oauth-code-cases.php','source_line':19,'message':'PRIVATE SQL TOKEN','password':'PRIVATE SQL TOKEN'}}));v=projector.project(p);self.assertTrue(v['diagnostic_available']);self.assertNotIn('PRIVATE',json.dumps(v));self.assertEqual(v['scope'],'native-oauth-code-producer-failure-v1')
   for raw in ['{"passed":true}', '{"passed":false,"passed":false}', 'PRIVATE INVALID']:
    p.write_text(raw);self.assertFalse(projector.project(p)['diagnostic_available'])
 def test_actual_private_stderr_only_fixed_early_protocol_is_reprojected(self):
  with tempfile.TemporaryDirectory(dir=Path(tempfile.gettempdir()).resolve())as tmp:
   receipt=Path(tmp)/'receipt';receipt.touch(mode=0o600);err=Path(tmp)/'native.stderr.private';err.touch(mode=0o600)
   early={'scope':'native-conduit-producer-failure-v1','passed':False,'stage':'focused-native-oauth-code-producer-owner','error_type':'RuntimeException','source_file':'oauth-code-cases.php','source_line':31,'password':'PRIVATE SQL TOKEN'}
   err.write_text('PRIVATE raw fatal text\n'+json.dumps(early)+'\n');v=projector.project(receipt,err);self.assertTrue(v['diagnostic_available']);self.assertEqual(v['source_line'],31);self.assertNotIn('PRIVATE',json.dumps(v))
   receipt.write_text(json.dumps({'passed':True}));self.assertFalse(projector.project(receipt,err)['diagnostic_available']);receipt.write_text('')
   for raw in ['PRIVATE unknown',json.dumps(dict(early,stage='focused-native-conduit-producer-owner')),'X'*65537]:
    err.write_text(raw);self.assertFalse(projector.project(receipt,err)['diagnostic_available'])
 def test_changed_PHP_or_bad_projected_scope_never_returns_untrusted_bytes(self):
  with tempfile.TemporaryDirectory(dir=Path(tempfile.gettempdir()).resolve())as tmp:
   p=Path(tmp)/'receipt';p.touch(mode=0o600);p.write_text(json.dumps({'batch':'native-oauth-code-producer-owner','passed':False,'failure':{}}))
   with patch.object(projector.gate,'read_source_checked',return_value=b'<?php\necho "PRIVATE";'),patch.object(projector.subprocess,'run',side_effect=AssertionError('untrusted PHP')):self.assertFalse(projector.project(p)['diagnostic_available'])
   with patch.object(projector.subprocess,'run',return_value=__import__('types').SimpleNamespace(returncode=0,stderr='',stdout='{"scope":"PRIVATE"}')):self.assertFalse(projector.project(p)['diagnostic_available'])
if __name__=='__main__':unittest.main()
