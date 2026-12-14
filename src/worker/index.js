// Worker do site: serve os arquivos estáticos (Astro) e a área /tiktok/,
// usada para conectar a conta do TikTok da Percepção e publicar vídeos.
// Segredos (Cloudflare › Workers › site › Settings › Variables and Secrets):
//   TIKTOK_CLIENT_KEY, TIKTOK_CLIENT_SECRET
//   RESEND_API_KEY (formulário Fale Conosco; envia para CONTATO_PARA)

const API = "https://open.tiktokapis.com/v2";
const SCOPES = "user.info.basic,video.publish,video.upload";
const VIDEO_TESTE = "/tiktok/video-teste.mp4";
const CONTATO_PARA = "contato@percepcaoia.com";
const CONTATO_DE = "Site Percepção I.A <site@percepcaoia.com>";

export default {
  async fetch(req, env) {
    const url = new URL(req.url);
    const p = url.pathname.replace(/\/+$/, "") || "/";
    if (p === "/contato/enviar" && req.method === "POST") return contato(req, env, url);
    try {
      if (p === "/tiktok") return inicio(req, env, url);
      if (p === "/tiktok/entrar") return entrar(env, url);
      if (p === "/tiktok/callback") return callback(req, env, url);
      if (p === "/tiktok/publicar" && req.method === "POST") return publicar(req, env, url);
      if (p === "/tiktok/status") return status(req, url);
      if (p === "/tiktok/sair") return sair(url);
    } catch (e) {
      return pagina("Erro", `<p class="erro">Algo deu errado: ${esc(e.message)}</p><p><a class="btn" href="/tiktok/">Voltar</a></p>`);
    }
    return env.ASSETS.fetch(req);
  },
};

function redirectUri(url) {
  return `${url.origin}/tiktok/callback/`;
}

function cookies(req) {
  const out = {};
  for (const c of (req.headers.get("Cookie") || "").split(";")) {
    const i = c.indexOf("=");
    if (i > 0) out[c.slice(0, i).trim()] = decodeURIComponent(c.slice(i + 1).trim());
  }
  return out;
}

function cookie(nome, valor, maxAge) {
  return `${nome}=${encodeURIComponent(valor)}; Path=/tiktok; HttpOnly; Secure; SameSite=Lax; Max-Age=${maxAge}`;
}

function esc(s) {
  return String(s ?? "").replace(/[&<>"']/g, (c) => ({ "&": "&amp;", "<": "&lt;", ">": "&gt;", '"': "&quot;", "'": "&#39;" }[c]));
}

async function api(caminho, token, corpo) {
  const r = await fetch(`${API}${caminho}`, {
    method: "POST",
    headers: { Authorization: `Bearer ${token}`, "Content-Type": "application/json; charset=UTF-8" },
    body: JSON.stringify(corpo || {}),
  });
  return r.json();
}

async function inicio(req, env, url) {
  const token = cookies(req).tt_token;
  if (!token) {
    return pagina("Publicar no TikTok", `
      <p>Área interna da equipe Percepção I.A. Conecte a conta do TikTok da Percepção para publicar o vídeo do dia.</p>
      <p><a class="btn" href="/tiktok/entrar/">Entrar com TikTok</a></p>
      <p class="mini">Ao continuar, você concorda com os <a href="/termos/">Termos</a> e a <a href="/privacidade/">Política de Privacidade</a>.</p>`);
  }
  const user = await fetch(`${API}/user/info/?fields=open_id,avatar_url,display_name`, {
    headers: { Authorization: `Bearer ${token}` },
  }).then((r) => r.json());
  if (user.error && user.error.code !== "ok") {
    return new Response(null, { status: 302, headers: { Location: "/tiktok/sair/" } });
  }
  const u = user.data.user;
  const ci = await api("/post/publish/creator_info/query/", token);
  const c = ci.data || {};
  const opcoes = (c.privacy_level_options || ["SELF_ONLY"])
    .map((o) => `<option value="${esc(o)}"${o === "SELF_ONLY" ? " selected" : ""}>${esc(rotuloPrivacidade(o))}</option>`)
    .join("");
  const hoje = new Date().toLocaleDateString("pt-BR", { timeZone: "America/Sao_Paulo" });
  return pagina("Publicar no TikTok", `
    <div class="conta"><img src="${esc(u.avatar_url)}" alt=""><div><strong>${esc(c.creator_nickname || u.display_name)}</strong><span>Conta conectada</span></div>
      <a class="sair" href="/tiktok/sair/">Desconectar</a></div>
    <form method="post" action="/tiktok/publicar/">
      <video src="${VIDEO_TESTE}" controls muted playsinline></video>
      <label>Legenda
        <textarea name="titulo" maxlength="2200">5 a 1 no STF: delegados da PF fora dos gabinetes? 🏛️ Fux divergiu e Mendonça pediu vista. Entenda em 1 minuto o que está em jogo. Siga a @percepcao.ia para o resumo das notícias todos os dias. #noticias #stf #politica #brasil #policiafederal #percepcaoia #resumododia #noticiasdodia</textarea></label>
      <label>Quem pode ver
        <select name="privacidade">${opcoes}</select></label>
      <div class="checks">
        <label><input type="checkbox" name="comentarios" checked${c.comment_disabled ? " disabled" : ""}> Permitir comentários</label>
        <label><input type="checkbox" name="duet"${c.duet_disabled ? " disabled" : ""}> Permitir Dueto</label>
        <label><input type="checkbox" name="stitch"${c.stitch_disabled ? " disabled" : ""}> Permitir Costura</label>
      </div>
      <p class="mini">Ao publicar, você concorda com a <a href="https://www.tiktok.com/legal/page/global/music-usage-confirmation/en" target="_blank" rel="noopener">Confirmação de uso de música</a> do TikTok. O vídeo pode levar alguns minutos para aparecer no perfil.</p>
      <button class="btn" type="submit">Publicar no TikTok</button>
    </form>`);
}

function rotuloPrivacidade(o) {
  return { PUBLIC_TO_EVERYONE: "Todos", MUTUAL_FOLLOW_FRIENDS: "Amigos", FOLLOWER_OF_CREATOR: "Seguidores", SELF_ONLY: "Somente eu" }[o] || o;
}

function entrar(env, url) {
  const state = crypto.randomUUID();
  const auth = new URL("https://www.tiktok.com/v2/auth/authorize/");
  auth.search = new URLSearchParams({
    client_key: env.TIKTOK_CLIENT_KEY,
    scope: SCOPES,
    response_type: "code",
    redirect_uri: redirectUri(url),
    state,
  });
  return new Response(null, { status: 302, headers: { Location: auth.toString(), "Set-Cookie": cookie("tt_state", state, 600) } });
}

async function callback(req, env, url) {
  const code = url.searchParams.get("code");
  if (!code || url.searchParams.get("state") !== cookies(req).tt_state) {
    return pagina("Erro", `<p class="erro">Login cancelado ou inválido.</p><p><a class="btn" href="/tiktok/">Tentar de novo</a></p>`);
  }
  const r = await fetch(`${API}/oauth/token/`, {
    method: "POST",
    headers: { "Content-Type": "application/x-www-form-urlencoded" },
    body: new URLSearchParams({
      client_key: env.TIKTOK_CLIENT_KEY,
      client_secret: env.TIKTOK_CLIENT_SECRET,
      code,
      grant_type: "authorization_code",
      redirect_uri: redirectUri(url),
    }),
  }).then((x) => x.json());
  if (!r.access_token) {
    return pagina("Erro", `<p class="erro">O TikTok recusou o login: ${esc(r.error_description || r.error)}</p><p><a class="btn" href="/tiktok/">Tentar de novo</a></p>`);
  }
  const h = new Headers({ Location: "/tiktok/" });
  h.append("Set-Cookie", cookie("tt_token", r.access_token, r.expires_in || 86400));
  h.append("Set-Cookie", cookie("tt_state", "", 0));
  return new Response(null, { status: 302, headers: h });
}

async function publicar(req, env, url) {
  const token = cookies(req).tt_token;
  if (!token) return new Response(null, { status: 302, headers: { Location: "/tiktok/" } });
  const f = await req.formData();
  // Envia o arquivo direto (FILE_UPLOAD): não depende de verificação de domínio.
  const arq = await env.ASSETS.fetch(new Request(`${url.origin}${VIDEO_TESTE}`));
  const bytes = await arq.arrayBuffer();
  const tam = bytes.byteLength;
  const r = await api("/post/publish/video/init/", token, {
    post_info: {
      title: String(f.get("titulo") || "").slice(0, 2200),
      privacy_level: f.get("privacidade") || "SELF_ONLY",
      disable_comment: !f.get("comentarios"),
      disable_duet: !f.get("duet"),
      disable_stitch: !f.get("stitch"),
    },
    source_info: { source: "FILE_UPLOAD", video_size: tam, chunk_size: tam, total_chunk_count: 1 },
  });
  const erro = (m) => pagina("Erro", `<p class="erro">Não foi possível publicar: ${esc(m)}</p><p><a class="btn" href="/tiktok/">Voltar</a></p>`);
  if (!r.data || !r.data.publish_id || !r.data.upload_url) return erro(r.error && r.error.message);
  const up = await fetch(r.data.upload_url, {
    method: "PUT",
    headers: { "Content-Type": "video/mp4", "Content-Range": `bytes 0-${tam - 1}/${tam}` },
    body: bytes,
  });
  if (!up.ok) return erro(`falha no envio do vídeo (${up.status})`);
  return new Response(null, { status: 302, headers: { Location: `/tiktok/status/?id=${encodeURIComponent(r.data.publish_id)}` } });
}

async function status(req, url) {
  const token = cookies(req).tt_token;
  const id = url.searchParams.get("id");
  let st = "PROCESSANDO";
  if (token && id) {
    const r = await api("/post/publish/status/fetch/", token, { publish_id: id });
    st = (r.data && r.data.status) || (r.error && r.error.message) || st;
  }
  const pronto = st === "PUBLISH_COMPLETE";
  return pagina("Publicar no TikTok", `
    <p class="${pronto ? "ok" : ""}">${pronto ? "✅ Vídeo publicado no TikTok!" : "⏳ Enviando para o TikTok…"}</p>
    <p class="mini">Status: ${esc(st)}</p>
    ${pronto ? `<p><a class="btn" href="/tiktok/">Voltar</a></p>` : `<meta http-equiv="refresh" content="4">`}`);
}

function sair(url) {
  const h = new Headers({ Location: "/tiktok/" });
  h.append("Set-Cookie", cookie("tt_token", "", 0));
  return new Response(null, { status: 302, headers: h });
}

function pagina(titulo, corpo) {
  return new Response(`<!doctype html><html lang="pt-BR"><head><meta charset="utf-8">
<meta name="viewport" content="width=device-width,initial-scale=1"><meta name="robots" content="noindex">
<title>${esc(titulo)} | Percepção I.A</title>
<link rel="preconnect" href="https://fonts.googleapis.com"><link href="https://fonts.googleapis.com/css2?family=Inter:wght@400;600;800&display=swap" rel="stylesheet">
<style>
*{box-sizing:border-box}body{margin:0;background:#272727;color:#F9F9F9;font-family:Inter,system-ui,sans-serif}
main{max-width:520px;margin:0 auto;padding:32px 20px}header{display:flex;align-items:center;gap:12px;margin-bottom:24px}
header img{width:56px;height:56px;border-radius:50%}h1{font-size:22px;margin:0}a{color:#FFC72C}
.btn{display:inline-block;background:#FFC72C;color:#141414;font-weight:800;padding:14px 22px;border-radius:10px;border:0;text-decoration:none;font-size:16px;cursor:pointer;width:100%;text-align:center}
.mini{color:#A8A8A8;font-size:13px}.erro{color:#ff8a80}.ok{font-size:20px;font-weight:800}
.conta{display:flex;align-items:center;gap:12px;background:#333;padding:12px;border-radius:12px;margin-bottom:16px}
.conta img{width:44px;height:44px;border-radius:50%}.conta span{display:block;color:#A8A8A8;font-size:13px}.sair{margin-left:auto;font-size:13px}
video{width:100%;max-height:420px;background:#000;border-radius:12px;margin-bottom:12px}
label{display:block;margin:12px 0;font-weight:600;font-size:14px}textarea,select{width:100%;margin-top:6px;background:#1d1d1d;color:#F9F9F9;border:1px solid #444;border-radius:8px;padding:10px;font:inherit}
textarea{min-height:80px}.checks label{font-weight:400;margin:6px 0}
</style></head><body><main><header><img src="/tiktok/logo.jpg" alt="Percepção I.A"><h1>${esc(titulo)}</h1></header>${corpo}</main></body></html>`,
    { headers: { "Content-Type": "text/html; charset=utf-8", "Cache-Control": "no-store" } });
}

// Fale Conosco: recebe o formulário e manda por e-mail (Resend).
async function contato(req, env, url) {
  const volta = (q) => new Response(null, { status: 303, headers: { Location: `/contato/?${q}` } });
  try {
    const f = await req.formData();
    if (f.get("_honey")) return volta("enviado=1"); // robô
    const nome = String(f.get("Nome") || "").trim().slice(0, 200);
    const email = String(f.get("email") || "").trim().slice(0, 200);
    const zap = String(f.get("WhatsApp") || "").trim().slice(0, 50);
    const msg = String(f.get("Mensagem") || "").trim().slice(0, 5000);
    if (!nome || !msg || !/^[^@\s]+@[^@\s]+\.[^@\s]+$/.test(email)) return volta("erro=1");
    if (!env.RESEND_API_KEY) return volta("erro=1");
    const html = `<h2>Nova mensagem pelo site</h2><p><b>Nome:</b> ${esc(nome)}<br><b>E-mail:</b> ${esc(email)}<br><b>WhatsApp:</b> ${esc(zap) || "—"}</p><p>${esc(msg).replace(/\n/g, "<br>")}</p>`;
    const r = await fetch("https://api.resend.com/emails", {
      method: "POST",
      headers: { Authorization: `Bearer ${env.RESEND_API_KEY}`, "Content-Type": "application/json" },
      body: JSON.stringify({ from: env.CONTATO_DE || CONTATO_DE, to: [env.CONTATO_PARA || CONTATO_PARA], reply_to: email, subject: `Fale Conosco: ${nome}`, html }),
    });
    if (!r.ok) { console.log("resend", r.status, await r.text()); return volta("erro=1"); }
    return volta("enviado=1");
  } catch (e) {
    console.log("contato", e.message);
    return volta("erro=1");
  }
}
