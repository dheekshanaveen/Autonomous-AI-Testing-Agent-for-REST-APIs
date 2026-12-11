"""Repository inventory and bounded OpenAPI test strategies.

No external dependencies. Unsupported schema assertions are never silently treated
as a complete validation pass.
"""
import ast
import copy
import json
from pathlib import Path
import re

SUPPORTED = {'$ref', 'type', 'required', 'properties', 'items', 'enum', 'const', 'minimum', 'maximum', 'exclusiveMinimum', 'exclusiveMaximum', 'minLength', 'maxLength', 'pattern', 'minItems', 'maxItems', 'additionalProperties', 'allOf', 'anyOf', 'oneOf', 'not', 'nullable'}
ANNOTATIONS = {'title', 'description', 'example', 'examples', 'default', 'deprecated', 'readOnly', 'writeOnly', '$schema', '$id'}


def dereference(schema, spec, seen=()):
    if not isinstance(schema, dict) or '$ref' not in schema:
        return schema
    ref = schema['$ref']
    if ref in seen or not ref.startswith('#/'):
        raise ValueError('Unsupported recursive or external schema reference: ' + ref)
    node = spec
    for part in ref[2:].split('/'):
        node = node[part.replace('~1', '/').replace('~0', '~')]
    return {**dereference(node, spec, seen + (ref,)), **{k: v for k, v in schema.items() if k != '$ref'}}


def unsupported(schema, spec, depth=0):
    if depth > 12:
        return ['schema depth limit']
    schema = dereference(schema, spec)
    if not isinstance(schema, dict):
        return []
    found = set(schema) - SUPPORTED - ANNOTATIONS
    for sub in schema.get('properties', {}).values():
        found.update(unsupported(sub, spec, depth+1))
    if isinstance(schema.get('items'), dict):
        found.update(unsupported(schema['items'], spec, depth+1))
    for key in ('allOf', 'oneOf', 'anyOf'):
        for sub in schema.get(key, []):
            found.update(unsupported(sub, spec, depth+1))
    for key in ('not', 'additionalProperties'):
        if isinstance(schema.get(key), dict):
            found.update(unsupported(schema[key], spec, depth+1))
    return sorted(found)


def validate(data, schema, spec, path='$', depth=0):
    if depth > 12:
        raise ValueError('Schema nesting exceeds validation limit')
    schema = dereference(schema, spec)
    if isinstance(schema, bool):
        return [] if schema else [path + ': schema forbids this value']
    if data is None and schema.get('nullable'):
        return []
    for key in ('allOf', 'anyOf', 'oneOf'):
        if key in schema:
            outcomes = [not validate(data, sub, spec, path, depth+1) for sub in schema[key]]
            if (key == 'allOf' and not all(outcomes)) or (key == 'anyOf' and not any(outcomes)) or (key == 'oneOf' and sum(outcomes) != 1):
                return [path + ': ' + key + ' constraint failed']
    if 'not' in schema and not validate(data, schema['not'], spec, path, depth+1):
        return [path + ': forbidden by not constraint']
    checks = {'object': lambda x:isinstance(x,dict), 'array':lambda x:isinstance(x,list), 'string':lambda x:isinstance(x,str), 'integer':lambda x:type(x) is int, 'number':lambda x:type(x) in (int,float), 'boolean':lambda x:type(x) is bool, 'null':lambda x:x is None}
    kind = schema.get('type')
    kinds = kind if isinstance(kind,list) else [kind]
    if kind and not any(checks.get(k,lambda x:False)(data) for k in kinds):
        return [path + ': wrong type; expected ' + str(kind)]
    errors = []
    if 'enum' in schema and not any(type(data) is type(v) and data == v for v in schema['enum']):
        errors.append(path + ': not in enum')
    if 'const' in schema and (type(data) is not type(schema['const']) or data != schema['const']):
        errors.append(path + ': differs from const')
    if type(data) in (int,float):
        for key, fails in [('minimum',lambda n:data<n),('maximum',lambda n:data>n),('exclusiveMinimum',lambda n:data<=n),('exclusiveMaximum',lambda n:data>=n)]:
            if key in schema and type(schema[key]) in (int,float) and fails(schema[key]):
                errors.append(path + ': ' + key + ' violated')
    if isinstance(data,str):
        if len(data) < schema.get('minLength',0) or len(data) > schema.get('maxLength',float('inf')):
            errors.append(path + ': string length constraint violated')
        if 'pattern' in schema and re.search(schema['pattern'],data) is None:
            errors.append(path + ': pattern violated')
    if isinstance(data,dict):
        errors += [path + '.' + k + ': missing required field' for k in schema.get('required',[]) if k not in data]
        for k,v in data.items():
            if k in schema.get('properties',{}):
                errors += validate(v,schema['properties'][k],spec,path+'.'+k,depth+1)
            elif schema.get('additionalProperties') is False:
                errors.append(path+'.'+k+': unexpected property')
            elif isinstance(schema.get('additionalProperties'),dict):
                errors += validate(v,schema['additionalProperties'],spec,path+'.'+k,depth+1)
    if isinstance(data,list):
        if len(data) < schema.get('minItems',0) or len(data) > schema.get('maxItems',float('inf')):
            errors.append(path+': array length violated')
        for i,v in enumerate(data):
            errors += validate(v,schema.get('items',{}),spec,path+'['+str(i)+']',depth+1)
    return errors


def example(schema,spec):
    schema=dereference(schema,spec)
    if not isinstance(schema,dict):
        raise ValueError('Cannot generate from boolean schema')
    for key in ('example','default','const'):
        if key in schema:
            return copy.deepcopy(schema[key])
    if schema.get('enum'):
        return schema['enum'][0]
    kind=schema.get('type')
    if kind=='object' or 'properties' in schema:
        return {k:example(v,spec) for k,v in schema.get('properties',{}).items() if k in schema.get('required',[])}
    if kind=='string':
        return 'x'*max(1,schema.get('minLength',1))
    if kind in ('integer','number'):
        return max(1,schema.get('minimum',1))
    if kind=='array':
        return [example(schema.get('items',{}),spec) for _ in range(schema.get('minItems',0))]
    if kind=='boolean':
        return True
    return None


def discover_protocol(spec,config):
    cases=[]
    for path,ops in spec.get('paths',{}).items():
        if '{' in path or path==config.get('auth',{}).get('path'):
            continue
        for method in ('get','post'):
            if method not in ops:
                continue
            op=ops[method]
            if any(p.get('required') for p in op.get('parameters',[])):
                continue
            request_schema=op.get('requestBody',{}).get('content',{}).get('application/json',{}).get('schema')
            payload=None
            if method=='post':
                if not request_schema or unsupported(request_schema,spec):
                    continue
                content=op['requestBody']['content']['application/json']
                payload=copy.deepcopy(content.get('example',example(request_schema,spec)))
                for rule in config.get('ownership',[]):
                    if any(v.get('content',{}).get('application/json',{}).get('schema',{}).get('$ref','').endswith('/'+rule['schema']) for v in op.get('responses',{}).values()):
                        payload=rule['create_body']
                if validate(payload,request_schema,spec):
                    continue
            responses=op.get('responses',{})
            if not responses:
                continue
            base={'kind':'response_contract','method':method.upper(),'read':path,'payload':payload,'responses':responses,'spec':spec,'auth_required':bool(op.get('security',spec.get('security',[]))), 'rule':'Response status and JSON body must match the documented OpenAPI response.'}
            cases.append(base)
            if method!='post' or not isinstance(payload,dict):
                continue
            expected=[int(k) for k in responses if k in ('400','422')]
            if not expected:
                continue
            schema=dereference(request_schema,spec)
            mutations=[]
            for key in schema.get('required',[]):
                altered=copy.deepcopy(payload)
                altered.pop(key,None)
                mutations.append(('missing '+key,altered))
            for key,sub in schema.get('properties',{}).items():
                if key not in payload:
                    continue
                sub=dereference(sub,spec)
                wrong=0 if sub.get('type')=='string' else 'invalid-type'
                altered=copy.deepcopy(payload); altered[key]=wrong
                mutations.append(('wrong type '+key,altered))
                if 'minimum' in sub:
                    altered=copy.deepcopy(payload); altered[key]=sub['minimum']-1
                    mutations.append(('below minimum '+key,altered))
            for label,body in mutations[:10]:
                if validate(body,request_schema,spec):
                    cases.append({**base,'kind':'invalid_input','payload':body,'control_payload':payload,'denials':expected,'mutation':label,'rule':'Schema-invalid JSON input ('+label+') must be rejected with a documented 400/422 response.'})
    return cases


def response_errors(response,case):
    code=str(response['status']); responses=case['responses']
    contract=responses.get(code) or responses.get(code[0]+'XX') or responses.get('default')
    if contract is None:
        return ['Undocumented HTTP status '+code],[]
    contract=dereference(contract,case['spec'])
    schema=contract.get('content',{}).get('application/json',{}).get('schema')
    if schema is None:
        return [],[]
    return validate(response['body'],schema,case['spec']),unsupported(schema,case['spec'])


def run_protocol(repo,config,case,Service,request,SetupGap,redact):
    evidence=[]
    with Service(repo,config) as service:
        token=None
        if case['auth_required']:
            if not config.get('accounts') or not config.get('auth'):
                raise SetupGap('Authenticated operation needs configured test accounts')
            auth=request(service.base,'POST',config['auth']['path'],config['accounts'][0]); evidence.append(redact(auth))
            if auth['status']!=200:
                raise SetupGap('Authentication failed for protocol check')
            token=auth['body'][config['auth']['token_field']]
        if case['kind']=='invalid_input':
            control=request(service.base,case['method'],case['read'],case['control_payload'],token); evidence.append(redact(control))
            if not 200<=control['status']<300:
                raise SetupGap('Valid control input was not accepted; invalid-input test is blocked')
        response=request(service.base,case['method'],case['read'],case['payload'],token); evidence.append(redact(response))
        errors,unknown=response_errors(response,case)
        if case['kind']=='invalid_input' and response['status'] not in case['denials']:
            errors.append('Invalid input did not receive the documented rejection')
        outcome='VIOLATION' if errors else ('INCONCLUSIVE' if unknown else 'PASS')
        # Signature deliberately excludes generated resource IDs and session tokens.
        return {'outcome':outcome,'signature':{'status':response['status'],'errors':errors},'schema_errors':errors,'unsupported_schema_keywords':unknown,'evidence':evidence}


def coverage_summary(spec,cases,config):
    operations=[m.upper()+' '+p for p,ops in spec.get('paths',{}).items() for m in ops if m in ('get','post','put','patch','delete','head','options')]
    tested={c.get('method','GET')+' '+c['read'] for c in cases}
    tested.update('POST '+c['create'] for c in cases if c['kind']=='ownership')
    return {'operations_discovered':operations,'operations_with_cases':sorted(tested),'operations_without_cases':[o for o in operations if o not in tested],'case_counts':{kind:sum(c['kind']==kind for c in cases) for kind in ('ownership','response_contract','invalid_input')},'generation_limits':['Only GET/POST without unresolved required parameters receive protocol cases.','Invalid-input cases require a valid control payload and documented 400/422 responses.','At most ten input mutations per operation.','Accounts and ownership policies remain explicit configuration.']}


def inspect_repository(repo):
    repo=Path(repo); frameworks=set(); routes=[]; entries=[]; manifests=[]; tests=[]; notes=[]
    ignored={'.git','.venv','venv','node_modules','__pycache__','.pytest_cache','reports'}
    import os
    for directory,dirs,files in os.walk(repo):
        dirs[:]=[d for d in dirs if d not in ignored]
        for name in files:
            p=Path(directory)/name; rel=p.relative_to(repo).as_posix()
            if name in {'pyproject.toml','requirements.txt','package.json','Pipfile','poetry.lock','uv.lock'}:
                manifests.append(rel)
            if name.startswith('test') and name.endswith('.py'):
                tests.append(rel)
            if p.suffix!='.py':
                continue
            try:
                tree=ast.parse(p.read_text(encoding='utf-8-sig'))
            except (ValueError,SyntaxError,OSError):
                notes.append('Could not parse '+rel); continue
            imports={n.module.split('.')[0] for n in ast.walk(tree) if isinstance(n,ast.ImportFrom) and n.module}
            imports.update(a.name.split('.')[0] for n in ast.walk(tree) if isinstance(n,ast.Import) for a in n.names)
            frameworks.update(imports & {'fastapi','flask','django','bottle'})
            stdlib_server = any(isinstance(n, ast.ClassDef) and any(isinstance(b, ast.Name) and b.id == 'BaseHTTPRequestHandler' for b in n.bases) for n in ast.walk(tree))
            if stdlib_server:
                frameworks.add('stdlib-http')
                if any(isinstance(n, ast.Call) and isinstance(n.func, ast.Name) and n.func.id == 'HTTPServer' for n in ast.walk(tree)):
                    text = p.read_text(encoding='utf-8-sig')
                    if '--port' in text:
                        entries.append({'framework':'stdlib-http','script':rel,'port_argument':'--port'})
            for n in ast.walk(tree):
                if isinstance(n,(ast.FunctionDef,ast.AsyncFunctionDef)):
                    if stdlib_server and n.name in {'do_GET','do_POST','do_PUT','do_DELETE','do_PATCH'}:
                        for test in ast.walk(n):
                            if isinstance(test, ast.Compare) and isinstance(test.left, ast.Attribute) and test.left.attr == 'path':
                                for value in test.comparators:
                                    if isinstance(value, ast.Constant) and isinstance(value.value, str) and value.value.startswith('/'):
                                        routes.append({'path':value.value,'method':n.name[3:],'file':rel,'line':test.lineno,'function':n.name})
                    for decorator in n.decorator_list:
                        if isinstance(decorator,ast.Call) and isinstance(decorator.func,ast.Attribute) and decorator.func.attr in {'get','post','put','patch','delete','route'} and decorator.args and isinstance(decorator.args[0],ast.Constant):
                            routes.append({'path':decorator.args[0].value,'method':decorator.func.attr.upper(),'file':rel,'line':n.lineno,'function':n.name})
                if isinstance(n,ast.Assign) and isinstance(n.value,ast.Call):
                    ctor=n.value.func
                    ctor_name=ctor.id if isinstance(ctor,ast.Name) else ''
                    for target in n.targets:
                        if isinstance(target,ast.Name) and ctor_name=='FastAPI':
                            entries.append({'framework':'fastapi','module':rel[:-3].replace('/','.'),'object':target.id})
    suggested={'health':'/health','openapi':'/openapi.json'}
    if len(entries)==1:
        entry=entries[0]
        if entry['framework'] == 'fastapi':
            suggested['start']=['{python}','-m','uvicorn',entry['module']+':'+entry['object'],'--host','127.0.0.1','--port','{port}']
        elif entry['framework'] == 'stdlib-http':
            suggested['start']=['{python}',entry['script'],'--port','{port}']
    if tests:
        suggested['baseline']=['{python}','-m','pytest','-q','-p','no:cacheprovider']
    return {'frameworks':sorted(frameworks),'manifests':manifests,'test_files':tests,'route_candidates':routes,'entry_point_candidates':entries,'suggested_config':suggested,'notes':notes+['Static hints do not prove application behavior or infer private resource policy.','Entry inference supports a single top-level FastAPI app or a stdlib HTTPServer script exposing --port; other launch commands need configuration.']}
