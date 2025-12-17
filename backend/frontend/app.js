const API_BASE = "http://localhost:8000";

function el(id){ return document.getElementById(id) }

function setResult(id, msg){ el(id).innerText = typeof msg === 'object' ? JSON.stringify(msg, null, 2) : String(msg) }

async function register(){
  const email = el('reg_email').value;
  const password = el('reg_password').value;
  try{
    const r = await fetch(API_BASE + '/register', {
      method:'POST', headers:{'Content-Type':'application/json'},
      body: JSON.stringify({email, password})
    });
    const data = await r.json().catch(()=>({status:r.status, text:r.statusText}));
    setResult('reg_result', data);
  }catch(e){ setResult('reg_result', e.message) }
}

async function login(){
  const email = el('login_email').value;
  const password = el('login_password').value;
  try{
    const r = await fetch(API_BASE + '/login', {
      method:'POST', headers:{'Content-Type':'application/json'},
      body: JSON.stringify({email, password})
    });
    const data = await r.json().catch(()=>({status:r.status, text:r.statusText}));
    if(r.ok && data.access_token){
      localStorage.setItem('access_token', data.access_token);
      setResult('login_result', 'Logged in — access token saved (localStorage).');
    }else{
      setResult('login_result', data);
    }
  }catch(e){ setResult('login_result', e.message) }
}

function logout(){
  localStorage.removeItem('access_token');
  setResult('login_result', '(logged out)');
}

async function listTx(){
  const token = localStorage.getItem('access_token');
  try{
    const r = await fetch(API_BASE + '/transactions', { headers: token ? { Authorization: `Bearer ${token}` } : {} });
    const data = await r.json().catch(()=>({status:r.status, text:r.statusText}));
    setResult('tx_out', data);
  }catch(e){ setResult('tx_out', e.message) }
}

// wire buttons
el('btn_register').addEventListener('click', register);
el('btn_login').addEventListener('click', login);
el('btn_logout').addEventListener('click', logout);
el('btn_list').addEventListener('click', listTx);

// show token if present
if(localStorage.getItem('access_token')){
  setResult('login_result', 'Access token present in localStorage');
}
