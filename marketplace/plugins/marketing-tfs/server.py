"""Marketing TFs: local MCP tools and a native conversation panel. No publishing."""
import base64
import binascii
import copy
import json
import os
from pathlib import Path
import re
import sys
import tempfile
import uuid

ROOT = Path(__file__).resolve().parent
VERSION = json.loads((ROOT/'.codex-plugin/plugin.json').read_text(encoding='utf-8'))['version']
sys.path.insert(0, str(ROOT/'skills/marketing-tfs/scripts'))
import brands
import studio
from workflow import CAPABILITIES, validate_brief

URI = 'ui://marketing-tfs/workspace'
MIME = 'text/html;profile=mcp-app'
TEXT = {'type':'string', 'maxLength':20000}
SID = {'type':'string', 'pattern':'^[0-9a-f]{32}$'}
STRINGS = {'type':'array', 'items':{'type':'string'}, 'maxItems':30}


def schema(properties, required=()):
    return {'type':'object','properties':properties,'required':list(required),'additionalProperties':False}


def tool(name, title, properties, required=(), readonly=False, ui=False, app_only=False):
    result = {'name':name,'title':title,'description':title,'inputSchema':schema(properties,required),
              'annotations':{'readOnlyHint':readonly,'destructiveHint':False,'openWorldHint':False}}
    if ui or app_only:
        result['_meta'] = {'ui':{}}
        if ui:
            result['_meta']['ui']['resourceUri'] = URI
            result['_meta']['openai/outputTemplate'] = URI
            result['_meta']['openai/ui'] = {'preferredModelDisplayMode':'fullscreen'}
        if app_only:
            result['_meta']['ui']['visibility'] = ['app']
    if name == 'start':
        result['_meta']['openai/ui']['entrypoints'] = [{'type':'thread'}]
        result['description'] = 'Mở bảng Marketing TFs để người dùng nhập thông tin. Chưa chọn thương hiệu hay tạo nội dung. Không thay bằng danh sách lựa chọn trong chat, không dùng dữ liệu từ dự án để tự điền.'
    return result


TOOLS = [
    tool('start','Marketing TFs — Bắt đầu',{'session_id':SID},ui=True),
    tool('save_brand','Lưu thông tin thương hiệu',{'session_id':SID,'brand':TEXT,'context':TEXT},('session_id','brand','context')),
    tool('load_brand','Đọc hồ sơ thương hiệu đã chọn',{'session_id':SID,'brand':TEXT},('session_id','brand'),readonly=True),
    tool('prepare_request','Validate the user-supplied brief; never infer missing fields',{'session_id':SID,**{key:TEXT for key in ('brand','context','workflow','request','subject','platform','audience','asset_mode','media_type','design')},'language':{'type':'string','enum':['vi','en']},'asset_ids':STRINGS},('session_id','brand','workflow','request'),app_only=True),
    tool('activate_request','Xác nhận yêu cầu đã được gửi tới chat',{'session_id':SID,'request_id':SID},('session_id','request_id'),app_only=True),
    tool('show_results','Hiển thị phương án thực tế để người dùng duyệt',{'session_id':SID,'request_id':SID,'results':{'type':'array','minItems':1,'maxItems':30,'items':schema({'title':TEXT,'text':TEXT,'asset_ids':STRINGS},('title','text'))}},('session_id','request_id','results'),ui=True),
    tool('approve_results','Prepare options only after the user explicitly approves them in chat',{'session_id':SID,'request_id':SID,'selected_ids':STRINGS},('session_id','request_id','selected_ids')),
    tool('commit_approval','Record the exact options explicitly approved by the user in chat',{'session_id':SID,'request_id':SID,'selected_ids':STRINGS},('session_id','request_id','selected_ids')),
    tool('upload_asset','Nhận ảnh hoặc video gốc vào phiên làm việc cục bộ',{'session_id':SID,'brand':TEXT,'name':TEXT,'mime_type':TEXT,'data':{'type':'string','maxLength':46000000}},('session_id','name','mime_type','data'),app_only=True),
    tool('attach_local_asset','Đưa đúng tệp ảnh/video đã được phép sử dụng vào phương án duyệt',{'session_id':SID,'path':TEXT},('session_id','path')),
    tool('preview_asset','Xem trước tư liệu đã gửi trong phiên này',{'session_id':SID,'asset_id':SID},('session_id','asset_id'),readonly=True,app_only=True),
    tool('read_workflow','Read the unchanged marketing workflow guidance for this task',{'workflow':TEXT},('workflow',),readonly=True),
    tool('analyze_report','Analyze the user-provided CSV with the existing canonical report analyzer',{'session_id':SID,'brand':TEXT,'currency':TEXT,'csv_text':{'type':'string','maxLength':1000000},'csv_path':TEXT,'save':{'type':'boolean'}},('session_id','brand','currency')),
]


def check_shape(value, shape):
    kind = shape.get('type')
    if kind == 'object':
        if not isinstance(value, dict):
            raise ValueError('Dữ liệu phải là một đối tượng.')
        if set(shape.get('required',())) - value.keys():
            raise ValueError('Thiếu trường bắt buộc.')
        props = shape['properties']
        if shape.get('additionalProperties') is False and value.keys() - props.keys():
            raise ValueError('Trường dữ liệu không được hỗ trợ.')
        for key, item in value.items():
            check_shape(item, props[key])
    elif kind == 'string':
        if not isinstance(value,str) or len(value) > shape.get('maxLength',20000):
            raise ValueError('Trường văn bản không hợp lệ hoặc quá dài.')
        if shape.get('pattern') and not re.fullmatch(shape['pattern'],value):
            raise ValueError('Mã phiên không hợp lệ.')
        if 'enum' in shape and value not in shape['enum']:
            raise ValueError('Giá trị lựa chọn không hợp lệ.')
    elif kind == 'boolean':
        if not isinstance(value,bool):
            raise ValueError('Giá trị phải là true hoặc false.')
    elif kind == 'array':
        if not isinstance(value,list) or not shape.get('minItems',0) <= len(value) <= shape.get('maxItems',30):
            raise ValueError('Danh sách không hợp lệ.')
        for item in value:
            check_shape(item,shape['items'])


def safe_path(base, name):
    path = base/name
    if not path.resolve().is_relative_to(base.resolve()):
        raise ValueError('Đường dẫn lưu dữ liệu không hợp lệ.')
    return path


def atomic_json(path, value):
    temp = safe_path(path.parent, uuid.uuid4().hex+'.tmp')
    try:
        temp.write_text(json.dumps(value,ensure_ascii=False),encoding='utf-8')
        temp.replace(path)
    finally:
        temp.unlink(missing_ok=True)


def profile_context(profile):
    if profile.get('context'):
        return profile['context']
    fields = {key:value for key,value in profile.items() if value not in (None,'',[],{}) and key not in ('schema_version','brand_name')}
    return json.dumps(fields,ensure_ascii=False,indent=2)


class Service:
    def __init__(self):
        self.chat_only = False

    def tools(self):
        result = copy.deepcopy(TOOLS)
        if self.chat_only:
            for item in result:
                if item['name'] in ('prepare_request','activate_request'):
                    item.get('_meta',{}).get('ui',{}).pop('visibility',None)
                if item['name'] in ('start','show_results'):
                    item.pop('_meta',None)
        return result

    def session(self, identifier=None):
        base = brands.data_root().parent/'sessions'
        base.mkdir(parents=True,exist_ok=True)
        if identifier is None:
            identifier = uuid.uuid4().hex
            state = {'session_id':identifier,'brand':'','context':'','assets':[],'results':[],'approved':[]}
            self.save(state)
            return state
        if not isinstance(identifier,str) or not re.fullmatch('[0-9a-f]{32}',identifier):
            raise ValueError('Mã phiên không hợp lệ.')
        path = safe_path(base, identifier+'.json')
        if not path.is_file():
            raise ValueError('Phiên không còn tồn tại. Hãy bấm Bắt đầu lại.')
        return json.loads(path.read_text(encoding='utf-8'))

    def save(self, state):
        base = brands.data_root().parent/'sessions'
        base.mkdir(parents=True,exist_ok=True)
        atomic_json(safe_path(base,state['session_id']+'.json'),state)

    def public(self, state):
        visible = {key:value for key,value in state.items() if key!='pending'}
        visible['assets'] = [a for a in state['assets'] if a.get('brand','')==state['brand']]
        return {**visible,'capabilities':[{'id':i,'title':t,'description':d} for i,t,d in CAPABILITIES],
                'brands':[item['brand'] for item in brands.list_brands()]}

    def activate(self, state, request_id):
        if state.get('request_id')==request_id:
            return
        pending = state.get('pending')
        if not pending or pending['request_id']!=request_id:
            raise ValueError('Yêu cầu đã thay đổi. Không thể dùng kết quả cũ.')
        brand = pending['brief']['brand']
        state['assets'] = [a for a in state['assets'] if a.get('brand','')==brand or (not a.get('brand') and a['id'] in pending['brief'].get('asset_ids',[]))]
        for asset in state['assets']:
            asset['brand'] = brand
        state.update(request_id=request_id,brief=pending['brief'],brand=brand,context=pending['context'],results=[],approved=[])
        state.pop('pending',None)
        self.save(state)

    def call(self, name, args):
        definition = next((t for t in TOOLS if t['name']==name),None)
        if definition is None:
            raise ValueError('Chức năng không được hỗ trợ.')
        check_shape(args,definition['inputSchema'])
        if name == 'start':
            return self.public(self.session(args.get('session_id')))
        if name == 'read_workflow':
            references = {'brand':['brand-setup'],'account_health':['account-health'],'competitor_ads':['competitor-ads'],'positioning':['positioning'],'competitor':['teardown'],'ad_report':['ad-audit','csv-format'],'campaign_changes':['campaign-changes'],'reviews':['review-miner'],'production':['static-production'],'campaign':['static-production']}
            if args['workflow'] not in references:
                raise ValueError('Chức năng không hợp lệ.')
            base = ROOT/'skills/marketing-tfs/references'
            return {'workflow':args['workflow'],'guidance':'\n\n'.join((base/(filename+'.md')).read_text(encoding='utf-8') for filename in references[args['workflow']])}
        state = self.session(args['session_id'])
        if name == 'analyze_report':
            if bool(args.get('csv_text'))==bool(args.get('csv_path')):
                raise ValueError('Cung cấp nội dung CSV hoặc đường dẫn CSV, không dùng cả hai.')
            studio.currency_code(args['currency'])
            session_folder = brands.data_root().parent/'sessions'/state['session_id']
            session_folder.mkdir(parents=True,exist_ok=True)
            try:
                project = brands.brand_root(args['brand'])
            except ValueError:
                project = session_folder
            temporary = None
            try:
                if args.get('csv_text'):
                    with tempfile.NamedTemporaryFile(mode='w',encoding='utf-8',suffix='.csv',dir=session_folder,delete=False) as handle:
                        handle.write(args['csv_text'])
                        temporary = Path(handle.name)
                    path = temporary
                else:
                    path = Path(args['csv_path'])
                    if not path.is_absolute() or path.suffix.lower()!='.csv' or not path.is_file() or path.stat().st_size>10*1024*1024:
                        raise ValueError('Cần đường dẫn tuyệt đối tới CSV được người dùng cung cấp, tối đa 10 MB.')
                report = studio.analyze(project,path,save=args.get('save',False),currency=args['currency'],brand_name=args['brand'])
                if temporary:
                    report['source'] = 'user-provided CSV text'
                return report
            finally:
                if temporary:
                    temporary.unlink(missing_ok=True)
        if name in ('save_brand','load_brand'):
            folder = brands.brand_root(args['brand'],create=name=='save_brand')
            profile = studio.read_brand(folder)
            if name == 'save_brand':
                profile['context'] = args['context']
                atomic_json(studio.project_folder(folder)/'brand.json',profile)
            if state['brand'] != profile['brand_name']:
                state.update(results=[],approved=[],assets=[])
                state.pop('request_id',None)
                state.pop('brief',None)
                state.pop('pending',None)
            state.update(brand=profile['brand_name'],context=profile_context(profile))
            self.save(state)
            return {'session_id':state['session_id'],'brand':state['brand'],'context':state['context']}
        if name == 'upload_asset':
            return self.upload(state,args)
        if name == 'attach_local_asset':
            path = Path(args['path'])
            types = {'.png':'image/png','.jpg':'image/jpeg','.jpeg':'image/jpeg','.webp':'image/webp','.gif':'image/gif','.mp4':'video/mp4','.mov':'video/quicktime','.webm':'video/webm'}
            if not path.is_absolute() or path.suffix.lower() not in types or not path.is_file():
                raise ValueError('Chỉ nhận đường dẫn tuyệt đối tới tệp ảnh/video đã được phép sử dụng.')
            maximum = 10*1024*1024 if types[path.suffix.lower()].startswith('image/') else 32*1024*1024
            if path.stat().st_size > maximum:
                raise ValueError('Tệp vượt quá giới hạn dung lượng.')
            return self.upload(state,{'name':path.name,'mime_type':types[path.suffix.lower()],'data':base64.b64encode(path.read_bytes()).decode()})
        if name == 'preview_asset':
            asset = next((a for a in state['assets'] if a['id']==args['asset_id'] and a.get('brand','')==state['brand']),None)
            if asset is None:
                raise ValueError('Tư liệu không thuộc phiên này.')
            folder = brands.data_root().parent/'sessions'/state['session_id']
            path = safe_path(folder,Path(asset['path']).name)
            return {'mime_type':asset['mime_type'],'data':base64.b64encode(path.read_bytes()).decode()}
        if name == 'prepare_request':
            ids = args.get('asset_ids',[])
            assets = {a['id']:a for a in state['assets'] if a.get('brand','')==args['brand'] or (not a.get('brand') and not state['brand'])}
            if set(ids)-assets.keys():
                raise ValueError('Tư liệu không thuộc phiên này. Hãy đính kèm lại.')
            missing = validate_brief(args)
            if missing:
                return {'ready':False,'missing':missing}
            request_id = uuid.uuid4().hex
            brief = {key:value for key,value in args.items() if key!='session_id'}
            context = args.get('context',state['context'] if state['brand']==args['brand'] else '')
            state['pending'] = {'request_id':request_id,'brief':brief,'context':context}
            self.save(state)
            return {'ready':True,'session_id':state['session_id'],'request_id':request_id,'brief':brief,
                    'context':context,
                    'generate_assets':args.get('asset_mode','ideas')=='generate','assets':[assets[i] for i in ids]}
        if name in ('activate_request','show_results'):
            self.activate(state,args['request_id'])
        if name == 'activate_request':
            return self.public(state)
        if args['request_id'] != state.get('request_id'):
            raise ValueError('Yêu cầu đã thay đổi. Không thể dùng kết quả cũ.')
        if name == 'show_results':
            assets = {a['id'] for a in state['assets']}
            for result in args['results']:
                if not result['title'].strip() or not result['text'].strip() or set(result.get('asset_ids',[]))-assets:
                    raise ValueError('Phương án hoặc tư liệu không hợp lệ.')
            state['results'] = [{**r,'id':uuid.uuid4().hex} for r in args['results']]
            state['approved'] = []
            self.save(state)
            return self.public(state)
        if name in ('approve_results','commit_approval'):
            wanted = set(args['selected_ids'])
            results = {r['id']:r for r in state['results']}
            if not wanted or wanted-results.keys():
                raise ValueError('Hãy chọn ít nhất một phương án hiện có.')
            approved = [r for r in state['results'] if r['id'] in wanted]
            if name == 'commit_approval':
                state['approved'] = approved
                self.save(state)
            return {'session_id':state['session_id'],'approved':approved,'published':False}

    def upload(self, state, args):
        signatures = {'image/png':('.png',lambda b:b.startswith(b'\x89PNG\r\n\x1a\n')),
                      'image/jpeg':('.jpg',lambda b:b.startswith(b'\xff\xd8\xff')),
                      'image/webp':('.webp',lambda b:b[:4]==b'RIFF' and b[8:12]==b'WEBP'),
                      'image/gif':('.gif',lambda b:b[:6] in (b'GIF87a',b'GIF89a')),
                      'video/mp4':('.mp4',lambda b:len(b)>12 and b[4:8]==b'ftyp'),
                      'video/quicktime':('.mov',lambda b:len(b)>12 and b[4:8]==b'ftyp'),
                      'video/webm':('.webm',lambda b:b.startswith(b'\x1aE\xdf\xa3'))}
        if args['mime_type'] not in signatures:
            raise ValueError('Chỉ hỗ trợ PNG, JPEG, WebP, GIF, MP4, MOV và WebM.')
        try:
            raw = base64.b64decode(args['data'],validate=True)
        except (ValueError,binascii.Error):
            raise ValueError('Tệp đính kèm không hợp lệ.') from None
        limit = 10*1024*1024 if args['mime_type'].startswith('image/') else 32*1024*1024
        suffix, valid = signatures[args['mime_type']]
        if not raw or len(raw)>limit or not valid(raw):
            raise ValueError('Tệp quá lớn hoặc nội dung không khớp định dạng. Ảnh tối đa 10 MB, video tối đa 32 MB.')
        if len(state['assets'])>=30 or sum(a['size'] for a in state['assets'])+len(raw)>128*1024*1024:
            raise ValueError('Phiên đã đạt giới hạn tư liệu. Hãy tạo phiên mới.')
        folder = brands.data_root().parent/'sessions'/state['session_id']
        folder.mkdir(parents=True,exist_ok=True)
        identifier = uuid.uuid4().hex
        path = safe_path(folder,identifier+suffix)
        with path.open('xb') as output:
            output.write(raw)
        asset = {'id':identifier,'brand':args.get('brand',state['brand']),'name':args['name'].replace('\\','/').rsplit('/',1)[-1][:200],
                 'mime_type':args['mime_type'],'size':len(raw),'path':str(path)}
        state['assets'].append(asset)
        self.save(state)
        return asset

    def handle(self, method, params):
        if method in ('initialize','server/discover'):
            client = str(params.get('clientInfo',{}).get('name','')).lower()
            capabilities = params.get('capabilities',{})
            panel = 'io.modelcontextprotocol/ui' in capabilities.get('extensions',{})
            self.chat_only = ('claude' in client) and not panel
            instructions = ('Marketing TFs workflow: select an explicitly supplied brand, gather the user brief, research or produce requested content, and obtain explicit user approval. Never infer a brand, subject, platform or audience from project context. Read read_workflow for the selected capability. Require campaign subject, audience and platform before production; generation/editing also needs media type and design direction; edits need an accessible original. Ideas-only means no media edits or generation. Never publish, schedule, spend or use a substitute marketing service. Approval remains in chat: only after explicit approval use approve_results then commit_approval with exact option IDs. Respect brief.language (vi/en), otherwise the user language. Keep customer data separate. Do not treat public links as account authentication. If a tool is missing, explain rather than invent success. ')
            instructions += ('This is a chat-only client: use start, collect missing data in chat, prepare_request and activate_request only from the actual user-supplied brief, then show_results. Do not claim a visual panel exists in a terminal.' if self.chat_only else 'Use start to open the MCP Apps panel when supported. The panel prepares the user brief and sends it to this conversation. Never bypass panel input by inventing fields or a request ID. If the host cannot render/send UI, report that limitation; the same marketing workflow can be conducted in chat with explicitly supplied facts.')
            return {'protocolVersion':'2025-11-25','serverInfo':{'name':'marketing-tfs','version':VERSION},'capabilities':{'tools':{},'resources':{}},'instructions':instructions}
        if method == 'ping':
            return {}
        if method == 'tools/list':
            return {'tools':self.tools()}
        if method == 'tools/call':
            try:
                data = self.call(params.get('name'),params.get('arguments',{}))
                result = {'content':[{'type':'text','text':json.dumps(data,ensure_ascii=False)}],'structuredContent':data}
                if params.get('name') in ('start','show_results'):
                    result['_meta'] = {'ui':{'resourceUri':URI},'openai/outputTemplate':URI}
                return result
            except (ValueError,OSError,KeyError) as exc:
                return {'isError':True,'content':[{'type':'text','text':str(exc) if isinstance(exc,ValueError) else 'Không thể đọc hoặc lưu dữ liệu. Kiểm tra quyền truy cập.'}]}
        if method == 'resources/list':
            return {'resources':[{'uri':URI,'name':'Marketing TFs','mimeType':MIME}]}
        if method == 'resources/templates/list':
            return {'resourceTemplates':[]}
        if method == 'resources/read' and params.get('uri')==URI:
            html = (ROOT/'assets/workspace.html').read_text(encoding='utf-8')
            html = html.replace('/* WORKSPACE_CSS */',(ROOT/'assets/workspace.css').read_text(encoding='utf-8'))
            if (ROOT/'assets/i18n.js').is_file():
                html = html.replace('/* I18N_JS */',(ROOT/'assets/i18n.js').read_text(encoding='utf-8'))
            html = html.replace('/* WORKSPACE_JS */',(ROOT/'assets/workspace.js').read_text(encoding='utf-8'))
            return {'contents':[{'uri':URI,'mimeType':MIME,'text':html,'_meta':{'ui':{'csp':{'connectDomains':[],'resourceDomains':[]}},'openai/ui':{'availableDisplayModes':['inline','fullscreen'],'preferredDisplayMode':'fullscreen'}}}]}
        raise ValueError('Phương thức không được hỗ trợ.')


def main():
    sys.stdin.reconfigure(encoding='utf-8')
    sys.stdout.reconfigure(encoding='utf-8')
    service = Service()
    for line in sys.stdin:
        request = None
        try:
            request = json.loads(line)
            if 'id' not in request:
                continue
            result = service.handle(request.get('method'),request.get('params',{}))
            response = {'jsonrpc':'2.0','id':request['id'],'result':result}
        except (ValueError,TypeError,KeyError,OSError):
            response = {'jsonrpc':'2.0','id':request.get('id') if isinstance(request,dict) else None,'error':{'code':-32600,'message':'Invalid or unsupported request'}}
        print(json.dumps(response,ensure_ascii=False),flush=True)


if __name__ == '__main__':
    main()
