# -*- coding: utf-8 -*-
"""
sincronizar_painel.py — atualiza os painéis da Central de Prevenção de Riscos das
Contas de Governo (Receita + Despesa) e regenera os dados, em um único passo.

O que faz:
  1) Copia o painel-mestre da RECEITA (RAP_Dashboard_COGES.html) para html/receita.html,
     ajustando o caminho do JS para js/RAP_dados.js;
  2) Copia o painel-mestre da DESPESA (SIGEF_Despesa_Dashboard.html) para html/despesa.html;
  3) Injeta em cada painel o botão de retorno à Central;
  4) Faz backup das versões anteriores;
  5) Executa o pipeline (atualizar.py) para regerar html/js/RAP_dados.js.

Uso:
  python scripts\\sincronizar_painel.py
  python scripts\\sincronizar_painel.py "C:\\...\\RAP_Dashboard_COGES.html" "C:\\...\\SIGEF_Despesa_Dashboard.html"
"""
import os, sys, shutil, datetime, re
sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
import config as C
import atualizar as A
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))  # pasta scripts/

HOME = ('<a href="index.html" style="position:fixed;top:10px;right:14px;z-index:99999;'
        'background:#B8893A;color:#14264A;font-weight:800;font-size:12px;padding:7px 13px;'
        'border-radius:20px;text-decoration:none;box-shadow:0 2px 6px rgba(0,0,0,.25)">'
        '‹ Central de Riscos</a>')

def _backup(destino, prefixo):
    if os.path.exists(destino):
        carimbo = datetime.datetime.now().strftime("%Y%m%d_%H%M%S")
        shutil.copy2(destino, os.path.join(C.PASTA_BACKUP, "%s_%s.html" % (prefixo, carimbo)))

def _copiar(origem, destino, ajustar_js=False, nome=""):
    if not os.path.exists(origem):
        A.log("Painel-mestre da %s nao encontrado (%s) — mantido o atual." % (nome, origem), "AVISO")
        return False
    with open(origem, "r", encoding="utf-8") as f:
        html = f.read()
    if ajustar_js:
        html = re.sub(r'<script src="(?:\./)?RAP_dados\.js"', '<script src="js/RAP_dados.js"', html)
    if "Central de Riscos</a>" not in html:
        html = re.sub(r'(<body[^>]*>)', r'\1\n' + HOME, html, count=1)
    _backup(destino, os.path.splitext(os.path.basename(destino))[0])
    with open(destino, "w", encoding="utf-8") as f:
        f.write(html)
    A.log("Painel da %s sincronizado: %s (%d KB)." % (nome, os.path.basename(destino), len(html)//1024))
    return True

def main():
    A.log("="*70); A.log("Central de Prevencao de Riscos — Sincronizacao dos paineis")
    os.makedirs(C.PASTA_BACKUP, exist_ok=True)
    try:
        rec = sys.argv[1] if len(sys.argv) > 1 else C.PAINEL_FONTE
        des = sys.argv[2] if len(sys.argv) > 2 else C.PAINEL_DESPESA_FONTE
        ok_r = _copiar(rec, C.RECEITA_HTML, ajustar_js=True, nome="RECEITA")
        _copiar(des, C.DESPESA_HTML, ajustar_js=False, nome="DESPESA")
        if not ok_r:
            raise A.ErroAmigavel(
                "Nao encontrei o painel-mestre da Receita.",
                "Informe o caminho como 1o argumento, ex.:\n"
                "  python scripts\\sincronizar_painel.py \"C:\\\\pasta\\\\RAP_Dashboard_COGES.html\"")
    except A.ErroAmigavel as e:
        A.log("PROBLEMA: %s" % e.problema, "ERRO"); A.log("COMO CORRIGIR: %s" % e.como_corrigir, "ERRO"); return 1
    except Exception as e:
        A.log("ERRO INESPERADO: %s" % e, "ERRO"); return 2
    A.log("Regenerando os dados da Receita…")
    cod = A.main()
    try:
        import gerar_portal_dados as G
        G.gerar()
    except Exception as e:
        A.log("Nao foi possivel atualizar o portal: %s" % e, "AVISO")
    try:
        _embutir_dados()
    except Exception as e:
        A.log("Nao foi possivel embutir os dados (self-contained): %s" % e, "AVISO")
    return cod

def _embutir_dados():
    """Torna cada painel AUTOSSUFICIENTE: injeta o conteúdo dos js/*.js
    diretamente no HTML, para funcionar em qualquer hospedagem (ex.: Netlify),
    mesmo sem a pasta js/. Executado ao final da sincronização."""
    MAP = {"index.html": "portal_dados.js", "receita.html": "RAP_dados.js",
           "conformidade.html": "saldos_dados.js"}
    n = 0
    for html, js in MAP.items():
        hp = os.path.join(C.PASTA_HTML, html); jp = os.path.join(C.PASTA_JS, js)
        if not (os.path.exists(hp) and os.path.exists(jp)):
            continue
        h = open(hp, encoding="utf-8").read()
        content = open(jp, encoding="utf-8").read()
        pat = re.compile(r'<script src="js/' + re.escape(js) + r'"[^>]*></script>')
        if pat.search(h):
            h = pat.sub(lambda m: '<script>\n' + content + '\n</script>', h, count=1)
            open(hp, "w", encoding="utf-8").write(h); n += 1
    A.log("Paineis autossuficientes (dados embutidos): %d arquivo(s)." % n)

if __name__ == "__main__":
    sys.exit(main())
