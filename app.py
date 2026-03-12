import os
import smtplib
from email.mime.multipart import MIMEMultipart
from email.mime.text import MIMEText
from email.mime.base import MIMEBase
from email import encoders
from flask import Flask, request, jsonify, send_from_directory
from flask_cors import CORS

app = Flask(__name__, static_folder='.')
CORS(app)

# ── CONFIGURAÇÕES DE E-MAIL ──────────────────────────────────────────────────
GMAIL_USER     = os.environ.get("GMAIL_USER", "ugabugayeh@gmail.com")
GMAIL_PASSWORD = os.environ.get("GMAIL_PASSWORD", "vycu hhkd bfoz pzun")
DEST_EMAIL     = "giancarlo.adv@protonmail.com"

# ── ROTA PRINCIPAL: serve o HTML ─────────────────────────────────────────────
@app.route("/")
def index():
    return send_from_directory(".", "formulario_expandido.html")

# ── ROTA DE ENVIO DO FORMULÁRIO ──────────────────────────────────────────────
@app.route("/enviar", methods=["POST"])
def enviar():
    try:
        dados = request.form.to_dict(flat=False)
        arquivo_curriculo = request.files.get("curriculo")

        # Monta o corpo do e-mail em HTML
        corpo_html = _montar_email_html(dados)
        corpo_texto = _montar_email_texto(dados)

        # Cria a mensagem
        msg = MIMEMultipart("alternative")
        msg["Subject"] = "Nova Candidatura: Advogado(a) de Alta Performance"
        msg["From"]    = f"GT Adv Recrutamento <{GMAIL_USER}>"
        msg["To"]      = DEST_EMAIL
        msg["Reply-To"] = dados.get("[S1] E-mail", [""])[0]

        msg.attach(MIMEText(corpo_texto, "plain", "utf-8"))
        msg.attach(MIMEText(corpo_html,  "html",  "utf-8"))

        # Anexa o currículo se enviado
        if arquivo_curriculo and arquivo_curriculo.filename:
            part = MIMEBase("application", "octet-stream")
            part.set_payload(arquivo_curriculo.read())
            encoders.encode_base64(part)
            nome_arquivo = arquivo_curriculo.filename
            part.add_header("Content-Disposition", f'attachment; filename="{nome_arquivo}"')
            msg.attach(part)

        # Envia via Gmail SMTP
        with smtplib.SMTP_SSL("smtp.gmail.com", 465) as servidor:
            servidor.login(GMAIL_USER, GMAIL_PASSWORD)
            servidor.sendmail(GMAIL_USER, DEST_EMAIL, msg.as_string())

        return jsonify({"status": "ok", "mensagem": "Candidatura enviada com sucesso!"})

    except Exception as e:
        print(f"ERRO ao enviar e-mail: {e}")
        return jsonify({"status": "erro", "mensagem": str(e)}), 500


# ── HELPERS ──────────────────────────────────────────────────────────────────
def _montar_email_html(dados: dict) -> str:
    secoes = {
        "S1": "Informações Básicas e Perfil Profissional",
        "S2": "Perfil Comportamental e Mentalidade",
        "S3": "Conhecimento Jurídico",
        "S4": "Tecnologia e Inteligência Artificial",
        "S5": "Ambição, Carreira e Alinhamento Cultural",
    }

    blocos = ""
    for codigo, titulo in secoes.items():
        campos_secao = {k: v for k, v in dados.items() if k.startswith(f"[{codigo}]")}
        if not campos_secao:
            continue

        linhas = ""
        for campo, valores in campos_secao.items():
            nome_limpo = campo.replace(f"[{codigo}] ", "")
            valor = " | ".join(v for v in valores if v.strip())
            if not valor:
                valor = "<em style='color:#888'>Não respondido</em>"
            linhas += f"""
            <tr>
              <td style="padding:10px 14px;border-bottom:1px solid #2a2a2a;color:#aaa;width:40%;vertical-align:top;font-size:13px;">{nome_limpo}</td>
              <td style="padding:10px 14px;border-bottom:1px solid #2a2a2a;color:#eaeaea;font-size:13px;">{valor}</td>
            </tr>"""

        blocos += f"""
        <div style="margin-bottom:28px;">
          <h3 style="background:#1a0a2e;color:#a77dff;padding:12px 16px;margin:0;font-size:14px;letter-spacing:1px;text-transform:uppercase;border-left:4px solid #a77dff;">
            {titulo}
          </h3>
          <table style="width:100%;border-collapse:collapse;background:#1a1a1a;">{linhas}
          </table>
        </div>"""

    candidato_nome = dados.get("[S1] Nome Completo", ["Candidato(a)"])[0]
    candidato_email = dados.get("[S1] E-mail", ["—"])[0]
    candidato_oab = dados.get("[S1] Número OAB", ["—"])[0]

    return f"""
<!DOCTYPE html>
<html>
<head><meta charset="UTF-8"></head>
<body style="margin:0;padding:0;background:#0d0d0d;font-family:Arial,sans-serif;">
  <div style="max-width:700px;margin:0 auto;background:#121212;border:1px solid #2a2a2a;">

    <!-- Cabeçalho -->
    <div style="background:linear-gradient(135deg,#1a0a2e,#0d0d0d);padding:32px 24px;text-align:center;border-bottom:2px solid #a77dff;">
      <p style="color:#a77dff;font-size:11px;letter-spacing:3px;text-transform:uppercase;margin:0 0 8px;">GT Adv — Processo Seletivo</p>
      <h1 style="color:#fff;font-size:22px;margin:0 0 8px;">Nova Candidatura Recebida</h1>
      <p style="color:#9a9a9a;font-size:13px;margin:0;">Advogado(a) de Alta Performance</p>
    </div>

    <!-- Resumo do candidato -->
    <div style="background:#1e1e1e;padding:20px 24px;border-bottom:1px solid #2a2a2a;">
      <table style="width:100%">
        <tr>
          <td style="color:#aaa;font-size:12px;">CANDIDATO(A)</td>
          <td style="color:#aaa;font-size:12px;">E-MAIL</td>
          <td style="color:#aaa;font-size:12px;">OAB</td>
        </tr>
        <tr>
          <td style="color:#fff;font-size:15px;font-weight:bold;padding-top:4px;">{candidato_nome}</td>
          <td style="color:#a77dff;font-size:14px;padding-top:4px;">{candidato_email}</td>
          <td style="color:#eaeaea;font-size:14px;padding-top:4px;">{candidato_oab}</td>
        </tr>
      </table>
    </div>

    <!-- Respostas por seção -->
    <div style="padding:24px;">
      {blocos}
    </div>

    <!-- Rodapé -->
    <div style="background:#0d0d0d;padding:16px 24px;text-align:center;border-top:1px solid #2a2a2a;">
      <p style="color:#555;font-size:11px;margin:0;">Este e-mail foi gerado automaticamente pelo sistema de recrutamento GT Adv.</p>
    </div>
  </div>
</body>
</html>"""


def _montar_email_texto(dados: dict) -> str:
    linhas = ["=" * 60, "NOVA CANDIDATURA — GT ADV", "=" * 60, ""]
    for campo, valores in dados.items():
        valor = " | ".join(v for v in valores if v.strip())
        linhas.append(f"{campo}: {valor}")
    linhas += ["", "=" * 60]
    return "\n".join(linhas)


if __name__ == "__main__":
    app.run(host="0.0.0.0", port=5050, debug=False)
