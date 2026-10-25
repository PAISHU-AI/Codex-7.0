import sys,json,hashlib,base64,io,tarfile,urllib.request,traceback,datetime
from pathlib import Path,PurePosixPath
out=Path(sys.argv[1]).resolve()
f=json.loads((out/'FROZEN-TARBALL3.json').read_text())
limits=f['limits']; whitelist=set(f['retained_exact_root_names']); rows=[]; attempts=[]
class NoRedirect(urllib.request.HTTPRedirectHandler):
    def redirect_request(self,req,fp,code,msg,headers,newurl):
        raise RuntimeError('redirect rejected: '+str(code))
opener=urllib.request.build_opener(NoRedirect)
def saveproof(status):
    proof={'schema':'cco-tarball3-license-carrier-actual-v1','status':status,'freeze_sha256':hashlib.sha256((out/'FROZEN-TARBALL3.json').read_bytes()).hexdigest(),'actual_requests':len(attempts),'attempts':attempts,'rows':rows,'tarballs_persisted':False,'filesystem_extraction':False,'vendor_execution':False,'unselected_vendor_members_semantically_read':False,'whole_bundle_rights_upgrade':False,'local_component_presence_and_byte_identity':'unknown; CTO separate proof required','writes_only_in':str(out),'mutation_authority':False}
    (out/'ACTUAL-PROOF.json').write_text(json.dumps(proof,ensure_ascii=False,indent=2)+'\n')
for row in f['rows']:
    attempt={'url':row['url'],'requested_at':datetime.datetime.now(datetime.timezone.utc).isoformat()};attempts.append(attempt)
    try:
        request=urllib.request.Request(row['url'],headers={'User-Agent':'PAISHU-exact-license-carrier-review'})
        with opener.open(request,timeout=25) as response:
            attempt.update(status=response.status,final_url=response.url)
            if response.headers.get('Content-Length') and int(response.headers['Content-Length'])>limits['download_bytes_each']:
                raise RuntimeError('Content-Length exceeds bounded download')
            archive=response.read(limits['download_bytes_each']+1)
        if len(archive)>limits['download_bytes_each']:raise RuntimeError('compressed download limit exceeded')
        actual_sri='sha512-'+base64.b64encode(hashlib.sha512(archive).digest()).decode('ascii')
        if actual_sri!=row['locked_sri']:raise RuntimeError('actual SHA512 SRI mismatch')
        record={'name':row['name'],'version':row['version'],'official_url':row['url'],'tarball_bytes':len(archive),'tarball_sha256':hashlib.sha256(archive).hexdigest(),'actual_sri':actual_sri,'locked_sri_matches':True,'retained_members':[],'scope':'exact published tarball root LICENSE/NOTICE/package metadata only'}
        with tarfile.open(fileobj=io.BytesIO(archive),mode='r:gz') as tar:
            members=[];names=set();total=0;selected=[];other_legal=[]
            for member in tar:
                members.append(member);name=member.name;parts=PurePosixPath(name).parts
                if len(members)>limits['member_count']:raise RuntimeError('member count limit exceeded')
                if name.startswith('/') or '\\' in name or '..' in parts or not parts or parts[0]!='package':raise RuntimeError('unsafe archive member path')
                if not (member.isfile() or member.isdir()):raise RuntimeError('link/special member rejected')
                if name in names:raise RuntimeError('duplicate member rejected')
                names.add(name);total+=member.size
                if total>limits['expanded_declared_bytes']:raise RuntimeError('expanded declared bytes limit exceeded')
                if name in whitelist:
                    selected.append(member)
                elif PurePosixPath(name).name.lower() in ['license','license.txt','license.md','notice','notice.txt','notice.md','thirdpartynotices.txt']:
                    other_legal.append(name)
            record.update(archive_member_count=len(members),archive_declared_expanded_bytes=total,all_headers_safe=True,other_named_legal_headers_not_read=other_legal)
            metadata=None;main_license=[]
            for member in selected:
                if not member.isfile():raise RuntimeError('selected member is not regular file')
                bound=limits['metadata_bytes_each'] if member.name=='package/package.json' else limits['retained_legal_bytes_each']
                if member.size>bound:raise RuntimeError('retained member size limit exceeded')
                handle=tar.extractfile(member)
                if handle is None:raise RuntimeError('member read unavailable')
                body=handle.read(bound+1)
                if len(body)!=member.size or len(body)>bound:raise RuntimeError('member byte length mismatch')
                sha=hashlib.sha256(body).hexdigest();e={'member':member.name,'bytes':len(body),'sha256':sha,'regular_file':True}
                if member.name=='package/package.json':
                    d=json.loads(body);metadata={k:d.get(k) for k in ['name','version','license','repository','dependencies','optionalDependencies','os']}
                    if d.get('name')!=row['name'] or d.get('version')!=row['version']:raise RuntimeError('package identity mismatch')
                    e['allowed_metadata']=metadata
                else:
                    body.decode('utf-8');dest=out/(row['name']+'-'+row['version']+'-'+PurePosixPath(member.name).name)
                    dest.write_bytes(body);e['saved_path']=str(dest)
                    if PurePosixPath(member.name).name.lower().startswith('license'):
                        ref=row['repository_license_reference'];rb=Path(ref['path']).read_bytes()
                        if hashlib.sha256(rb).hexdigest()!=ref['sha256']:raise RuntimeError('fixed repository license prehash drift')
                        e.update(repository_license_sha256=ref['sha256'],byte_identical_to_fixed_repository_license=body==rb);main_license.append(e)
                record['retained_members'].append(e)
            if metadata is None or not main_license:raise RuntimeError('missing exact package metadata or root LICENSE')
            record.update(package_identity_verified=True,package_license_assertion=metadata['license'],root_license_verified=True,notice_member_paths=[e['member'] for e in record['retained_members'] if 'notice' in e['member'].lower()],notice_absence_scope='complete parsed tar header set within bounds; only named root notice carrier paths inspected; not blanket dependency or binary rights closure')
        rows.append(record);saveproof('partial');print(json.dumps({'component':row['name'],'sri_matches':True,'members':record['archive_member_count'],'expanded_bytes':total,'retained':[e['member'] for e in record['retained_members']],'license_byte_identical':[e['byte_identical_to_fixed_repository_license'] for e in main_license]}),flush=True)
        del archive
    except Exception as exc:
        attempt['failure']=repr(exc);saveproof('partial')
        failure={'failed_component':row['name'],'url':row['url'],'exception':repr(exc),'actual_requests':len(attempts),'equivalent_retries':0,'repair_owner':'Primary'}
        (out/'FIRST-FAILURE.json').write_text(json.dumps(failure,indent=2)+'\n');traceback.print_exc();sys.exit(1)
saveproof('complete_exact_carrier_scope')
print('bounded carrier verification complete; no local or whole-package rights upgrade',flush=True)
