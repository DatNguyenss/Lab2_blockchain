const $ = id => document.getElementById(id);
let state, token, kind = 'p2pkh', step = 0, timer = null, busy = false;
const fmt = n => new Intl.NumberFormat('vi-VN').format(n);
const esc = s => String(s ?? '').replace(/[&<>"']/g, c => ({'&':'&amp;','<':'&lt;','>':'&gt;','"':'&quot;',"'":'&#39;'}[c]));
const code = value => `<code>${esc(value)}</code>`;
const descriptions = {
  OP_DUP:'Nhân đôi phần tử trên đỉnh stack, ở đây là public key.',
  OP_HASH160:'Băm phần tử trên đỉnh bằng SHA-256 rồi RIPEMD-160.',
  OP_EQUALVERIFY:'So sánh hai phần tử trên đỉnh. Khác nhau thì Script thất bại; bằng nhau thì bỏ cả hai.',
  OP_EQUAL:'So sánh hai phần tử trên đỉnh và đẩy kết quả boolean vào stack.',
  OP_CHECKSIG:'Kiểm tra chữ ký với public key và sighash của giao dịch; đẩy kết quả boolean.',
  OP_CHECKMULTISIG:'Đối chiếu chữ ký theo thứ tự public key. RedeemScript này cần đủ 2 chữ ký; opcode còn tiêu thụ dummy rỗng.',
  OP_0:'Đẩy phần tử rỗng. Trong multisig đây là dummy do đặc điểm lịch sử của CHECKMULTISIG.',
  OP_2:'Đẩy số 2: số chữ ký cần có hoặc tổng số public key trong redeemScript.',
  END:'Kết thúc phase Script hiện tại. Xem kết quả verifier để biết toàn bộ giao dịch có hợp lệ hay không.'
};
function stop(){if(timer)clearInterval(timer);timer=null;$('play').textContent='Tự chạy';}
async function act(action, values = {}) {
  if (busy) return;
  busy=true; stop(); render();
  $('message').className=''; $('message').textContent='Đang xử lý…';
  try {
    const response = await fetch('/api/action',{method:'POST',headers:{'Content-Type':'application/json','X-Demo-Token':token},body:JSON.stringify({action,kind,...values})});
    const data = await response.json();
    if (!response.ok) throw new Error(data.error || 'Không thực hiện được thao tác.');
    state=data.state; step=0;
    const messages={setup:'Đã tạo ví. Hãy cấp UTXO mô phỏng để bắt đầu.',fund:'Đã cấp UTXO mô phỏng. Bạn có thể tạo giao dịch.',build:'Đã tạo giao dịch chưa ký. Kiểm tra output và phí trước khi ký.',sign_a:'Alice đã ký giao dịch.',sign_b:'Bob đã ký giao dịch.',combine:'Đã ghép đủ hai chữ ký theo thứ tự public key.',verify:'Đã chạy verifier. Xem kết quả và stack bên dưới.',tamper:'Đã kiểm tra bản sao bị sửa output. Giao dịch gốc được giữ nguyên.',missing:'Đã thử thực thi Script chỉ với một chữ ký.',reset:'Đã bắt đầu phiên mới. Bấm tạo ví để tiếp tục.'};
    $('message').textContent=messages[action];
  } catch(error) {$('message').textContent=error.message; $('message').className='error';}
  finally {busy=false;render();}
}
function walletCard(title, role, wallet) {
  if (!wallet) return `<article class="wallet"><span class="role">${role}</span><h3>${title}</h3><p>Tạo ví để xem địa chỉ và điều kiện khóa.</p></article>`;
  return `<article class="wallet"><span class="role">${role}</span><h3>${title}</h3>${code(wallet.address)}<details><summary>Public key & Script</summary>${wallet.public_key_hex?`<p>Public key nén</p>${code(wallet.public_key_hex)}<p>HASH160(public key)</p>${code(wallet.pubkey_hash_hex)}`:`<p>RedeemScript</p>${code(wallet.redeem_asm)}<p>HASH160(redeemScript)</p>${code(wallet.script_hash_hex)}`}<p>Locking script</p>${code(wallet.script_asm)}<p>Script hex</p>${code(wallet.script_pubkey_hex)}</details></article>`;
}
function render(){
  if(!state)return;
  const c=state.cases[kind], multi=kind==='multisig', ready=!!state.vault;
  const signed=!!c.signed, draft=c.draft, partials=Object.keys(c.partials);
  document.querySelectorAll('.tab').forEach(b=>{b.classList.toggle('active',b.dataset.kind===kind);b.disabled=busy;b.setAttribute('aria-pressed',b.dataset.kind===kind);});
  $('wallets').innerHTML=walletCard('Alice','SIGNER A · NGƯỜI GỬI',state.wallets.alice)+walletCard('Bob','SIGNER B · NGƯỜI NHẬN',state.wallets.bob)+walletCard('Vault 2-of-2','P2SH · QUỸ CHUNG',state.vault);
  $('setup').disabled=busy||ready;$('reset').disabled=busy;
  $('fund-form').querySelector('button').disabled=busy||!ready;
  $('build').disabled=busy||!c.utxo;
  $('sign-a').disabled=busy||!draft||(multi?partials.includes('alice'):signed);
  $('sign-b').hidden=!multi;$('sign-b').disabled=busy||!draft||partials.includes('bob');
  $('combine').hidden=!multi;$('combine').disabled=busy||partials.length!==2||signed;
  $('verify').disabled=busy||!signed;$('tamper').disabled=busy||!signed;
  $('missing').hidden=!multi;$('missing').disabled=busy||partials.length!==1;
  $('signature-count').textContent=multi?`${partials.length}/2`:`${signed?1:0}/1`;
  $('sign-a').textContent=(multi?partials.includes('alice'):signed)?'Alice đã ký':'Alice ký';
  $('sign-b').textContent=partials.includes('bob')?'Bob đã ký':'Bob ký';
  const verified=c.result?.scenario==='verify' && c.result.verification.ok;
  const stages=[['Ví',ready],['UTXO',!!c.utxo],['Giao dịch',!!draft],['Ký',signed],['Verify',verified]];
  $('progress').innerHTML=stages.map(([name,done])=>`<li class="${done?'done':''}">${name}</li>`).join('');
  $('flow-title').textContent=multi?'Quỹ Alice + Bob gửi cho Bob':'Alice gửi tiền cho Bob';
  $('tx-status').textContent=verified?'LOCAL VERIFIED':signed?'ĐÃ KÝ':draft?'CHỜ KÝ':'CHƯA TẠO';
  let source=`<div class="coin"><span class="name">${multi?'VAULT 2-OF-2':'UTXO CỦA ALICE'}</span><strong>${c.utxo?fmt(c.utxo.value_sat)+' sat':'Chưa có UTXO'}</strong><small>${multi?'Cần Alice và Bob cùng ký':'Cần chữ ký Alice'}</small></div>`;
  let outputs=draft?draft.outputs.map(o=>`<div class="coin ${o.is_change?'change':''}"><span class="name">${o.is_change?'TRẢ LẠI '+(multi?'VAULT':'ALICE'):'BOB NHẬN'}</span><strong>${fmt(o.value_sat)} sat</strong></div>`).join('')+`<div class="coin fee"><span class="name">PHÍ · KHÔNG PHẢI OUTPUT</span><strong>${fmt(draft.fee_sat)} sat</strong></div>`:'<div class="empty">Cấp UTXO và tạo giao dịch để xem tiền được phân bổ.</div>';
  $('flow').innerHTML=source+'<div class="flow-arrow" aria-hidden="true">→</div><div class="outputs">'+outputs+'</div>';
  $('conservation').textContent=draft?`${fmt(c.utxo.value_sat)} = ${draft.outputs.map(o=>fmt(o.value_sat)).join(' + ')} + ${fmt(draft.fee_sat)} sat`:'Input = tiền gửi + tiền thừa + phí';
  $('tx-details').innerHTML=draft?`<p>Outpoint của input (txid:vout)</p>${code(c.utxo.txid+':'+c.utxo.vout)}<p>Draft ID</p>${code(draft.draft_id)}<p>Phí mục tiêu: ${draft.fee_rate_target} sat/vB · Size ước lượng: ${draft.estimated_vsize} vB</p><p>Locking script</p>${code((multi?state.vault:state.wallets.alice).script_asm)}${multi?'<p>RedeemScript</p>'+code(state.vault.redeem_asm):''}${signed?`<p>TXID offline (không có trên explorer)</p>${code(c.signed.txid)}<p>Phí thực tế: ${esc(c.signed.fee_rate_actual)}</p><p>Raw signed transaction</p>${code(c.signed.raw_tx_hex)}`:'<p>Chưa ký: input chưa có scriptSig mở khóa.</p>'}`:'<p>Chưa có giao dịch.</p>';
  renderTrace();
}
function renderTrace(){
  const result=state.cases[kind].result;
  $('trace-content').hidden=!result;
  if(!result){$('verdict').textContent='CHƯA XÁC MINH';$('verdict').className='badge neutral';$('result-description').textContent='Ký và xác minh giao dịch để xem các snapshot từ interpreter thực.';return;}
  const v=result.verification, negative=result.scenario!=='verify';
  $('verdict').textContent=v.ok?'PASS · SCRIPT HỢP LỆ':'FAIL · SCRIPT TỪ CHỐI';
  $('verdict').className='badge '+(v.ok?'pass':'fail');
  $('result-description').textContent=result.title+'. '+(negative&&!v.ok?'Đã từ chối đúng tình huống thử nghiệm. ':'')+v.human_message+(v.error_code?' Mã lỗi: '+v.error_code:'');
  const trace=v.trace; step=Math.min(step,Math.max(0,trace.length-1));
  $('step').max=Math.max(0,trace.length-1);$('step').value=step;
  $('step-counter').textContent=trace.length?`${step+1}/${trace.length}`:'0/0';
  $('prev').disabled=step===0;$('next').disabled=step>=trace.length-1;$('play').disabled=!trace.length;
  const t=trace[step];
  $('phase').textContent=t?t.phase:'Không có snapshot';$('opcode').textContent=t?t.opcode:'Verifier dừng trước snapshot';
  $('opcode-help').textContent=t?(descriptions[t.opcode]||'Đẩy dữ liệu (chữ ký, public key hoặc script) vào stack theo bytes trong Script.'):'Xem mã lỗi của verifier.';
  $('stack').innerHTML=t&&t.stack_before.length?[...t.stack_before].reverse().map((item,i)=>`<div class="stack-item"><small>${i===0?'ĐỈNH STACK':'PHẦN TỬ '+(i+1)}</small>${code(item===''?'(rỗng)':item)}</div>`).join(''):'<div class="empty">Stack rỗng</div>';
  $('trace-json').textContent=JSON.stringify(v,null,2);
}
document.querySelectorAll('.tab').forEach(b=>b.addEventListener('click',()=>{stop();kind=b.dataset.kind;step=0;render();}));
for(const [id,action] of Object.entries({setup:'setup',reset:'reset','sign-a':'sign_a','sign-b':'sign_b',combine:'combine',verify:'verify',tamper:'tamper',missing:'missing'}))$(id).addEventListener('click',()=>act(action));
$('fund-form').addEventListener('submit',e=>{e.preventDefault();act('fund',{value:Number($('fund-value').value)});});
$('build-form').addEventListener('submit',e=>{e.preventDefault();act('build',{amount:Number($('amount').value),rate:Number($('rate').value)});});
$('prev').addEventListener('click',()=>{stop();step=Math.max(0,step-1);renderTrace();});
$('next').addEventListener('click',()=>{stop();step++;renderTrace();});
$('step').addEventListener('input',e=>{stop();step=Number(e.target.value);renderTrace();});
$('play').addEventListener('click',()=>{if(timer){stop();return;}const count=state.cases[kind].result.verification.trace.length;if(step>=count-1)step=0;renderTrace();$('play').textContent='Tạm dừng';timer=setInterval(()=>{if(step>=count-1){stop();return;}step++;renderTrace();},1000);});
fetch('/api/state').then(async r=>{if(!r.ok)throw new Error('Không kết nối được server.');return r.json();}).then(data=>{state=data.state;token=data.token;render();$('message').textContent='Bắt đầu bằng cách tạo ví Alice & Bob. Bạn có thể chuyển qua lại giữa hai Task.';}).catch(e=>{$('message').textContent=e.message+' Hãy tải lại trang.';$('message').className='error';});
