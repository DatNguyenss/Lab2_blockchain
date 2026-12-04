const $ = id => document.getElementById(id);
const esc = x => String(x ?? '').replace(/[&<>"']/g, c => ({'&':'&amp;','<':'&lt;','>':'&gt;','"':'&quot;',"'":'&#39;'}[c]));
const fmt = n => new Intl.NumberFormat('vi-VN').format(n);
const code = x => `<code>${esc(x)}</code>`;
let state, token, network = localStorage.getItem('lab-network') || 'testnet4', kind = 'p2pkh';
if (!['offline','testnet4','testnet3','regtest'].includes(network)) network='testnet4';
let busy=false, utxos=[], traceResult=null, chainResult=null, step=0, timer=null, preview=null;
const messages={create_wallet:'Đã tạo và lưu ví cùng private key local.',create_vault:'Đã lưu redeemScript và địa chỉ P2SH.',utxos:'Đã tra UTXO confirmed trên mạng đang chọn.',fees:'Đã lấy mức phí đề nghị; bạn vẫn có thể tự chọn trong giới hạn.',fund:'Đã cấp funding mô phỏng OFFLINE_TEST.',build:'Đã lưu draft. Kiểm tra người nhận, số tiền, tiền thừa và phí trước khi ký.',sign:'Đã ký và lưu kết quả.',combine:'Đã ghép và xác minh đủ hai chữ ký.',verify:'Đã kiểm tra Script; xem kết quả và stack bên dưới.',broadcast:'Backend đã nhận giao dịch. Hãy cập nhật trạng thái để kiểm tra confirmation.',status:'Đã tra trạng thái và output thực tế của giao dịch.',import_draft:'Đã kiểm tra và lưu unsigned draft.',import_partial:'Đã kiểm tra mật mã và lưu partial signature.',export_draft:'Đã tải unsigned draft.',export_partial:'Đã tải partial signature. Chỉ chuyển cho bên phối hợp đã đồng ý.',evidence:'Đã tải bằng chứng theo dữ liệu hiện tại.',missing:'Đã kiểm tra trường hợp chỉ có một chữ ký.',tamper:'Đã kiểm tra bản sao bị sửa output; giữ nguyên giao dịch gốc.',lookup:'Đã tra giao dịch trên mạng đang chọn.',select:'Đã mở giao dịch đã lưu.'};
const descriptions={OP_DUP:'Nhân đôi phần tử trên đỉnh stack.',OP_HASH160:'Băm SHA-256 rồi RIPEMD-160 phần tử trên đỉnh.',OP_EQUALVERIFY:'So sánh hai phần tử. Nếu khác nhau thì dừng lỗi, nếu bằng nhau thì bỏ cả hai.',OP_EQUAL:'So sánh hai phần tử và đẩy kết quả boolean.',OP_CHECKSIG:'Kiểm tra chữ ký theo public key và sighash của giao dịch.',OP_CHECKMULTISIG:'Kiểm tra đủ số chữ ký theo thứ tự public key, đồng thời tiêu thụ dummy rỗng.',OP_0:'Đẩy phần tử rỗng; dùng làm dummy trong CHECKMULTISIG.',OP_2:'Đẩy số 2, dùng cho threshold và số public key.',END:'Kết thúc phase Script. Kết quả cuối do verifier quyết định.'};
function stop(){if(timer)clearInterval(timer);timer=null;$('play').textContent='Tự chạy';}
function notice(text,error=false){$('message').textContent=text;$('message').className=error?'error':'';}
function selectedId(){return state?.selected?.draft.draft_id || null;}
function remember(){localStorage.setItem('lab-network',network);localStorage.setItem('lab-draft-'+network,selectedId()||'');}
function options(id,items,placeholder){const el=$(id),old=el.value;el.innerHTML=`<option value="">${esc(placeholder)}</option>`+items.map(([value,label])=>`<option value="${esc(value)}">${esc(label)}</option>`).join('');if(items.some(([value])=>value===old))el.value=old;}
function sender(){const list=kind==='p2pkh'?state.wallets:state.vaults;return list.find(w=>w.alias===$('sender').value);}
function allPublic(){return [...state.wallets,...state.vaults];}
function walletCard(w,vault=false){return `<article class="wallet"><span class="role">${vault?'P2SH 2-OF-2':'P2PKH · KEY NÉN SECP256K1'}</span><h3>${esc(w.alias)}</h3>${code(w.address)}<button data-copy="${esc(w.address)}">Sao chép địa chỉ</button><details><summary>${vault?'RedeemScript & khóa tham gia':'Public key & Script'}</summary>${vault?'<p>Public keys theo thứ tự</p>'+w.ordered_public_keys.map(code).join('')+'<p>RedeemScript ASM</p>'+code(w.redeem_asm)+'<p>RedeemScript hex</p>'+code(w.redeem_script_hex)+'<p>HASH160(redeemScript)</p>'+code(w.script_hash_hex):'<p>Public key</p>'+code(w.public_key_hex)+'<p>HASH160(public key)</p>'+code(w.pubkey_hash_hex)}<p>Locking script ASM</p>${code(w.script_asm)}<p>Locking script hex</p>${code(w.script_pubkey_hex)}</details></article>`;}
async function load(selected=selectedId(),quiet=false){
  const params=new URLSearchParams({network});if(selected)params.set('draft',selected);
  const response=await fetch('/api/work/state?'+params);const data=await response.json();
  if(!response.ok)throw new Error(data.error);
  state=data.state;token=data.token;if(state.selected)kind=state.selected.draft.script_type==='p2sh'?'multisig':'p2pkh';remember();render();
  if(!quiet)notice('Đã đọc dữ liệu đã lưu. Chọn ví hoặc mở một giao dịch để tiếp tục.');
}
async function act(action,values={}){
  if(busy)return null;busy=true;stop();render();notice('Đang xử lý…');
  try{
    const payload={action,network,draft_id:selectedId(),...values};
    const response=await fetch('/api/work/action',{method:'POST',headers:{'Content-Type':'application/json','X-Demo-Token':token},body:JSON.stringify(payload)});
    const data=await response.json();if(!response.ok)throw new Error(data.error||'Thao tác thất bại.');
    state=data.state;remember();
    if(state.selected)kind=state.selected.draft.script_type==='p2sh'?'multisig':'p2pkh';
    if(['build','select','import_draft'].includes(action)){traceResult=null;chainResult=null;step=0;}
    if(['verify','tamper','missing'].includes(action)){traceResult=data.result;step=0;}
    if(['utxos','fund'].includes(action)){utxos=data.result;renderUtxos();}
    if(action==='fees')$('rate').value=data.result.fee_rate;
    if(action==='status')chainResult=data.result;
    if(action==='lookup')$('lookup-result').innerHTML=lookupHtml(data.result);
    if(data.result?.document)download(data.result.document,data.result.filename);
    notice(messages[action]||'Đã thực hiện thao tác.');
    if(action==='broadcast_preview')openBroadcast(data.result);
    return data;
  }catch(error){
    // Reload local history even after UNKNOWN so the page never offers an automatic retry.
    try{await load(selectedId(),true);}catch(_ignored){}
    notice(error.message,true);return null;
  }finally{busy=false;render();}
}
function render(){
  if(!state)return;
  document.querySelectorAll('button').forEach(b=>b.disabled=busy);
  document.querySelectorAll('input[type=file]').forEach(b=>b.disabled=busy);
  $('network').value=network;$('network').disabled=busy;
  $('network-badge').textContent=state.mode;$('storage-path').textContent='Thư mục dữ liệu: '+state.storage_path;
  $('network-title').textContent=network==='offline'?'Luyện tập bằng dữ liệu local':'Làm việc trên '+state.mode;
  $('network-help').textContent=network==='offline'?'Funding mô phỏng; chữ ký và verifier thật. Không broadcast, không có block confirmation.':network==='regtest'?'Cần Bitcoin Core Regtest localhost và cookie RPC. Funding bằng ví node; đây không phải public testnet.':'Nhận test BTC từ faucet, chọn UTXO confirmed rồi tạo giao dịch. Chỉ gửi khi bạn xác nhận đầy đủ người nhận, số tiền và phí.';
  $('wallets').innerHTML=state.wallets.length?state.wallets.map(w=>walletCard(w)).join(''):'<p class="hint">Chưa có ví ở mạng này. Tạo ví bằng tên riêng ở phía trên.</p>';
  $('vaults').innerHTML=state.vaults.length?state.vaults.map(w=>walletCard(w,true)).join(''):'<p>Chưa có quỹ multisig.</p>';
  for(const id of ['member-a','member-b','signer'])options(id,state.wallets.map(w=>[w.alias,w.alias]),'Chọn ví');
  options('sender',(kind==='p2pkh'?state.wallets:state.vaults).map(w=>[w.alias,w.alias+' · '+w.address]),'Chọn ví/quỹ gửi');
  $('sender').disabled=busy;
  $('addresses').innerHTML=allPublic().map(w=>`<option value="${esc(w.address)}">${esc(w.alias)}</option>`).join('');
  if(!$('recipient').value && state.wallets.some(w=>w.alias==='bob'))$('recipient').value=state.wallets.find(w=>w.alias==='bob').address;
  document.querySelectorAll('.tab').forEach(b=>{b.classList.toggle('active',b.dataset.kind===kind);b.setAttribute('aria-pressed',b.dataset.kind===kind);});
  $('task-heading').textContent=kind==='p2pkh'?'Task 1 · P2PKH':'Task 2 · P2SH 2-of-2';
  $('offline-fund').hidden=network!=='offline';
  $('fetch-utxos').disabled=busy||!sender();$('offline-fund').querySelector('button').disabled=busy||!sender();
  $('build').disabled=busy||!sender()||!$('outpoint').value;
  const source=sender();
  $('funding-info').innerHTML=source?'<p class="hint">Địa chỉ nhận funding</p>'+code(source.address)+`<button data-copy="${esc(source.address)}">Sao chép địa chỉ nhận</button>`+(network==='testnet4'?'<a class="funding-link" href="https://coinfaucet.eu/en/btc-testnet4/" target="_blank" rel="noopener noreferrer">Mở faucet Testnet4</a>':'')+'<p class="hint">Với P2SH: nhận faucet trực tiếp nếu được hỗ trợ, hoặc dùng Task 1 gửi test coin vào địa chỉ quỹ này.</p>':'';
  const drafts=state.drafts.filter(d=>(d.script_type==='p2sh'?'multisig':'p2pkh')===kind);
  options('drafts',drafts.map(d=>[d.draft_id,`${d.draft_id.slice(0,12)} · ${fmt(d.amount_sat)} sat · ${d.status}`]),'Chọn giao dịch đã lưu');
  $('drafts').value=selectedId()||'';$('drafts').disabled=busy;$('draft-count').textContent=drafts.length+' GIAO DỊCH';
  renderDraft();renderTrace();
  $('history').innerHTML=state.history.length?state.history.map(h=>`<div class="history-row"><div><strong>${esc(h.status)} · ${esc(h.purpose)}</strong>${code(h.txid)}<p class="hint">${esc(h.timestamp)}</p></div><button data-open="${esc(h.draft_id)}">Mở giao dịch</button></div>`).join(''):'<p>Chưa có lần broadcast nào trong mạng này.</p>';
  document.querySelectorAll('[data-copy],[data-open],[data-partial]').forEach(b=>b.disabled=busy);
  $('confirm-broadcast').disabled=busy||!preview||$('confirmation').value!==preview.confirmation_token;
}
function renderUtxos(){
  options('outpoint',utxos.map(u=>[u.txid+':'+u.vout,`${fmt(u.value_sat)} sat · ${u.txid.slice(0,14)}…:${u.vout}`]),utxos.length?'Chọn đúng UTXO muốn dùng':'Chưa có UTXO confirmed');
  if(utxos.length===1)$('outpoint').value=utxos[0].txid+':'+utxos[0].vout;
  $('utxo-note').textContent=utxos.length?`Có ${utxos.length} UTXO confirmed phù hợp. Chọn một input.`:'Chưa có UTXO confirmed. Kiểm tra đúng mạng, funding và chờ block; dùng TXID funding để tra cứu phía bên phải.';
}
function renderDraft(){
  const current=state.selected;$('draft-area').hidden=!current;$('draft-empty').hidden=!!current;
  if(!current)return;
  const {draft:d,signed:s,partials,history:h}=current,multi=d.script_type==='p2sh',input=d.prevouts[0];
  $('draft-title').textContent=multi?'Chi tiêu quỹ P2SH 2-of-2':'Chi tiêu UTXO P2PKH';
  $('tx-status').textContent=h?.status||(s?'SIGNED LOCAL':'UNSIGNED');
  $('tx-status').className='badge '+(h?.status.startsWith('CONFIRMED')?'pass':'neutral');
  $('flow').innerHTML=`<div class="coin"><span class="name">INPUT · ${multi?'P2SH':'P2PKH'}</span><strong>${fmt(input.value_sat)} sat</strong><small>${esc(d.sender_address)}</small></div><div class="flow-arrow" aria-hidden="true">→</div><div class="outputs">`+d.outputs.map(o=>`<div class="coin ${o.is_change?'change':''}"><span class="name">${o.is_change?'TIỀN THỪA':'NGƯỜI NHẬN'}</span><strong>${fmt(o.value_sat)} sat</strong><small>${esc(o.address)}</small></div>`).join('')+`<div class="coin fee"><span class="name">PHÍ · KHÔNG PHẢI OUTPUT</span><strong>${fmt(d.fee_sat)} sat</strong></div></div>`;
  $('equation').textContent=`${fmt(input.value_sat)} = ${d.outputs.map(o=>fmt(o.value_sat)).join(' + ')} + ${fmt(d.fee_sat)} sat`;
  $('warnings').innerHTML=d.warnings.map(w=>`<p class="notice">${esc(w)}</p>`).join('');
  $('tx-details').innerHTML='<p>Draft ID</p>'+code(d.draft_id)+'<p>Outpoint (txid:vout)</p>'+code(input.txid+':'+input.vout)+'<p>Locking script hex</p>'+code(input.script_pubkey_hex)+(multi?'<p>RedeemScript hex</p>'+code(d.redeem_script_hex):'')+`<p>Fee mục tiêu: ${d.fee_rate_target} sat/vB · Size ước lượng: ${d.estimated_vsize} vB</p>`+(s?'<p>TXID '+(network==='offline'?'OFFLINE · không có trên explorer':'')+'</p>'+code(s.txid)+'<p>scriptSig ASM</p>'+code(current.script_sig_asm)+'<p>Raw signed transaction (giữ local trước khi gửi)</p>'+code(s.raw_tx_hex)+`<p>Size thực tế: ${s.vsize} vB · Fee thực tế: ${esc(s.fee_rate_actual)}</p>`:'<p>Chưa có giao dịch signed/finalized.</p>');
  $('signature-count').textContent=multi?`${partials.length}/2 partial`:(s?'1/1':'0/1');
  $('partials').innerHTML=partials.map(p=>'<div class="partial"><span>Partial đã xác minh · '+esc(p.pubkey_hex.slice(0,16))+'…</span>'+code(p.pubkey_hex)+`<button data-partial="${esc(p.pubkey_hex)}">Tải partial này</button></div>`).join('');
  $('sign').disabled=busy||!!h||!$('signer').value;
  $('combine').hidden=!multi;$('combine').disabled=busy||!!h||partials.length!==2;
  $('verify').disabled=busy||!s;$('tamper').disabled=busy||!s;
  $('missing').hidden=!multi;$('missing').disabled=busy||partials.length!==1;
  $('partial-import-label').hidden=!multi;$('partial-import-label').classList.toggle('disabled',busy||!!h);
  $('import-partial').disabled=busy||!!h;
  $('preview-broadcast').disabled=busy||!s||network==='offline'||(!!h&&h.status!=='REJECTED');
  $('status').disabled=busy||!s||network==='offline';$('evidence').disabled=busy||!s;
  $('chain-result').innerHTML=(h?`<div class="notice ${h.status.startsWith('CONFIRMED')?'good':''}"><strong>${esc(h.status)}</strong>${code(h.txid)}${h.block_height?'<p>Block height: '+esc(h.block_height)+'</p>':''}${current.explorer_url?`<a href="${esc(current.explorer_url)}" target="_blank" rel="noopener noreferrer">Xem trên explorer</a>`:''}</div>`:'')+(chainResult?lookupHtml(chainResult)+(chainResult.recipient_matches!==undefined?`<p class="notice ${chainResult.recipient_matches?'good':'bad'}">${chainResult.recipient_matches?'Output người nhận khớp số tiền và Script trong draft.':'Output thực tế không khớp draft; cần kiểm tra.'}</p>`:''):'');
}
function lookupHtml(result){return `<div class="notice"><strong>${esc(result.status.status)}</strong>${result.status.block_height?'<p>Block height: '+esc(result.status.block_height)+'</p>':''}${result.explorer_url?`<p><a href="${esc(result.explorer_url)}" target="_blank" rel="noopener noreferrer">Mở explorer</a></p>`:''}</div>`+(result.transaction?.outputs||[]).map(o=>`<div class="chain-output"><strong>Output ${o.vout} · ${fmt(o.value_sat)} sat</strong>${code(o.address||o.script_pubkey_hex)}</div>`).join('');}
function renderTrace(){
  $('trace-content').hidden=!traceResult;
  if(!traceResult){$('verdict').textContent='CHƯA XÁC MINH';$('verdict').className='badge neutral';$('result-description').textContent='Xác minh một giao dịch để xem từng opcode. Local verify không thay cho kiểm tra của node.';return;}
  const v=traceResult.verification,trace=v.trace;step=Math.max(0,Math.min(step,trace.length-1));
  $('verdict').textContent=v.ok?'PASS · SCRIPT HỢP LỆ':'FAIL · SCRIPT TỪ CHỐI';$('verdict').className='badge '+(v.ok?'pass':'fail');
  $('result-description').textContent=(traceResult.scenario==='tamper'?'Bản sao giảm output 1 sat. ':traceResult.scenario==='missing'?'Chỉ một chữ ký. ':'Giao dịch gốc. ')+v.human_message+(v.error_code?' Mã lỗi: '+v.error_code:'');
  $('step').max=Math.max(0,trace.length-1);$('step').value=step;$('step-counter').textContent=trace.length?`${step+1}/${trace.length}`:'0/0';
  $('prev').disabled=busy||step===0;$('next').disabled=busy||step>=trace.length-1;$('play').disabled=busy||!trace.length;
  const t=trace[step];$('phase').textContent=t?.phase||'';$('opcode').textContent=t?.opcode||'Không có snapshot';$('opcode-help').textContent=t?(descriptions[t.opcode]||'Đẩy dữ liệu (chữ ký, public key hoặc script) vào stack.'):'Verifier dừng trước khi cung cấp snapshot.';
  $('stack').innerHTML=t?.stack_before.length?[...t.stack_before].reverse().map((value,i)=>`<div class="stack-item"><small>${i?'PHẦN TỬ '+(i+1):'ĐỈNH STACK'}</small>${code(value||'(rỗng)')}</div>`).join(''):'<div class="empty">Stack rỗng</div>';
  $('trace-json').textContent=JSON.stringify(v,null,2);
}
function download(doc,filename){const url=URL.createObjectURL(new Blob([JSON.stringify(doc,null,2)],{type:'application/json'}));const a=document.createElement('a');a.href=url;a.download=filename;a.click();setTimeout(()=>URL.revokeObjectURL(url),1000);}
function openBroadcast(data){preview={...data,draft_id:selectedId(),network};$('broadcast-preview').innerHTML='<p>Mạng</p>'+code(data.network)+'<p>TXID</p>'+code(data.txid)+data.outputs.map(o=>`<div class="notice"><strong>${o.is_change?'Tiền thừa':'Người nhận'} · ${fmt(o.value_sat)} sat</strong>${code(o.address)}</div>`).join('')+`<p>Phí: <strong>${fmt(data.fee_sat)} sat</strong> · ${esc(data.fee_rate_actual)} · ${data.vsize} vB</p>`+data.warnings.map(w=>`<p class="notice">${esc(w)}</p>`).join('')+'<p>Chuỗi cần tự gõ để đồng ý gửi:</p><code class="critical-token">'+esc(data.confirmation_token)+'</code>';$('confirmation').value='';$('confirm-broadcast').disabled=true;$('broadcast-dialog').showModal();}
function clearSelection(){stop();traceResult=null;chainResult=null;step=0;}
document.addEventListener('click',async e=>{const b=e.target.closest('button');if(!b)return;if(b.dataset.copy){try{await navigator.clipboard.writeText(b.dataset.copy);notice('Đã sao chép địa chỉ công khai.');}catch(_e){notice('Trình duyệt không cho sao chép; hãy chọn địa chỉ trên màn hình.',true);}}if(b.dataset.open)await act('select',{draft_id:b.dataset.open});if(b.dataset.partial)await act('export_partial',{pubkey:b.dataset.partial});});
document.querySelectorAll('.tab').forEach(b=>b.addEventListener('click',()=>{clearSelection();kind=b.dataset.kind;state.selected=null;utxos=[];renderUtxos();render();remember();}));
$('network').addEventListener('change',async()=>{const previous=network;network=$('network').value;clearSelection();utxos=[];$('recipient').value='';$('lookup-result').innerHTML='';renderUtxos();busy=true;render();try{await load(null);}catch(e){network=previous;notice(e.message,true);}finally{busy=false;render();}});
$('reload').addEventListener('click',async()=>{try{await load();}catch(e){notice(e.message,true);}});
$('wallet-form').addEventListener('submit',e=>{e.preventDefault();act('create_wallet',{alias:$('wallet-alias').value.trim()});});
$('vault-form').addEventListener('submit',e=>{e.preventDefault();act('create_vault',{alias:$('vault-alias').value.trim(),pub_a:$('pub-a').value.trim(),pub_b:$('pub-b').value.trim()});});
for(const [id,field] of [['member-a','pub-a'],['member-b','pub-b']])$(id).addEventListener('change',()=>{const wallet=state.wallets.find(w=>w.alias===$(id).value);if(wallet)$(field).value=wallet.public_key_hex;});
$('sender').addEventListener('change',()=>{utxos=[];renderUtxos();render();});
$('outpoint').addEventListener('change',render);$('signer').addEventListener('change',render);
$('fetch-utxos').addEventListener('click',()=>act('utxos',{address:sender().address}));
$('fees').addEventListener('click',()=>act('fees'));
$('offline-fund').addEventListener('submit',e=>{e.preventDefault();act('fund',{address:sender().address,value:Number($('fixture-value').value)});});
$('spend-all').addEventListener('change',()=>{$('amount').disabled=$('spend-all').checked;$('amount').required=!$('spend-all').checked;});
$('build-form').addEventListener('submit',e=>{e.preventDefault();act('build',{kind,sender:$('sender').value,outpoint:$('outpoint').value,recipient:$('recipient').value.trim(),amount:Number($('amount').value),rate:Number($('rate').value),spend_all:$('spend-all').checked,absorb_dust:$('absorb-dust').checked});});
$('drafts').addEventListener('change',()=>{if($('drafts').value)act('select',{draft_id:$('drafts').value});});
$('sign').addEventListener('click',()=>act('sign',{signer:$('signer').value}));
for(const [id,action] of Object.entries({combine:'combine',verify:'verify',status:'status',evidence:'evidence',tamper:'tamper',missing:'missing','export-draft':'export_draft','preview-broadcast':'broadcast_preview'}))$(id).addEventListener('click',()=>act(action));
for(const [id,action] of [['import-draft','import_draft'],['import-partial','import_partial']])$(id).addEventListener('change',async e=>{const file=e.target.files[0];if(!file)return;try{if(file.size>2000000)throw new Error('File JSON quá lớn.');const document=JSON.parse(await file.text());await act(action,{document});}catch(err){notice('Không nhập được file JSON: '+(err instanceof SyntaxError?'sai định dạng JSON.':err.message),true);}finally{e.target.value='';}});
$('lookup-form').addEventListener('submit',e=>{e.preventDefault();act('lookup',{txid:$('lookup-txid').value.trim()});});
$('confirmation').addEventListener('input',()=>{$('confirm-broadcast').disabled=busy||$('confirmation').value!==preview?.confirmation_token;});
$('cancel-broadcast').addEventListener('click',()=>{$('broadcast-dialog').close();preview=null;notice('Đã hủy; không gửi giao dịch.');});
$('broadcast-dialog').addEventListener('cancel',()=>{preview=null;notice('Đã hủy; không gửi giao dịch.');});
$('broadcast-form').addEventListener('submit',async e=>{e.preventDefault();if(!preview||$('confirmation').value!==preview.confirmation_token)return;const p=preview;preview=null;$('broadcast-dialog').close();await act('broadcast',{network:p.network,draft_id:p.draft_id,confirmation:$('confirmation').value});});
$('prev').addEventListener('click',()=>{stop();step--;renderTrace();});$('next').addEventListener('click',()=>{stop();step++;renderTrace();});$('step').addEventListener('input',e=>{stop();step=Number(e.target.value);renderTrace();});
$('play').addEventListener('click',()=>{if(timer){stop();return;}const count=traceResult.verification.trace.length;if(step>=count-1)step=0;$('play').textContent='Tạm dừng';renderTrace();timer=setInterval(()=>{if(step>=count-1){stop();return;}step++;renderTrace();},1000);});
load(localStorage.getItem('lab-draft-'+network)||null).catch(async()=>{try{await load(null);}catch(e){notice(e.message+' Hãy kiểm tra server và tải lại trang.',true);}});
