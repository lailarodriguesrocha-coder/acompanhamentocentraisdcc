# -*- coding: utf-8 -*-
"""
atualizar.py — RAP (Receita Analytics Preditiva) — Contabilidade Geral do Estado de Rondônia.

O que este programa faz, em uma frase:
  Lê a planilha dados/Receita.xlsx, confere se está tudo certo, guarda uma cópia de
  segurança e atualiza automaticamente o painel (html/index.html), sem ninguém precisar
  digitar nada nem entender de programação.

Como usar:
  1) Coloque a planilha atualizada em  dados/Receita.xlsx
  2) Dê dois cliques em  Atualizar.bat
  3) Abra  html/index.html  no navegador.

Autor: COGES/RO — Diretoria Central de Contabilidade.
"""
import os, sys, json, shutil, datetime, traceback

# Garante que importa o config.py que está ao lado deste arquivo
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import config as C

# ----------------------------------------------------------------------------- LOG
def _agora():
    return datetime.datetime.now().strftime("%Y-%m-%d %H:%M:%S")

def log(msg, nivel="INFO"):
    linha = "[%s] %-7s %s" % (_agora(), nivel, msg)
    print(linha)
    try:
        os.makedirs(C.PASTA_LOGS, exist_ok=True)
        arq = os.path.join(C.PASTA_LOGS, "atualizacao_%s.log" % datetime.date.today().isoformat())
        with open(arq, "a", encoding="utf-8") as f:
            f.write(linha + "\n")
    except Exception:
        pass

class ErroAmigavel(Exception):
    """Erro com mensagem clara para o usuário e instrução de correção."""
    def __init__(self, problema, como_corrigir):
        self.problema = problema
        self.como_corrigir = como_corrigir
        super().__init__(problema)

# ----------------------------------------------------------------------------- DEPENDÊNCIAS
def checar_dependencias():
    try:
        import openpyxl  # noqa
    except ImportError:
        raise ErroAmigavel(
            "A biblioteca 'openpyxl' não está instalada.",
            "Dê dois cliques em Instalar.bat (uma única vez) e tente novamente.")

# ----------------------------------------------------------------------------- BACKUP
def fazer_backup():
    os.makedirs(C.PASTA_BACKUP, exist_ok=True)
    carimbo = datetime.datetime.now().strftime("%Y%m%d_%H%M%S")
    feitos = []
    if os.path.exists(C.PLANILHA):
        dest = os.path.join(C.PASTA_BACKUP, "Receita_%s.xlsx" % carimbo)
        shutil.copy2(C.PLANILHA, dest); feitos.append(os.path.basename(dest))
    if os.path.exists(C.SAIDA_JS):
        dest = os.path.join(C.PASTA_BACKUP, "RAP_dados_%s.js" % carimbo)
        shutil.copy2(C.SAIDA_JS, dest); feitos.append(os.path.basename(dest))
    # limpa backups antigos (mantém os MAX_BACKUPS mais recentes de cada tipo)
    _limpar_backups("Receita_"); _limpar_backups("RAP_dados_")
    if feitos:
        log("Backup criado: " + ", ".join(feitos))
    return feitos

def _limpar_backups(prefixo):
    try:
        itens = sorted([f for f in os.listdir(C.PASTA_BACKUP) if f.startswith(prefixo)])
        for f in itens[:-C.MAX_BACKUPS]:
            os.remove(os.path.join(C.PASTA_BACKUP, f))
    except Exception:
        pass

# ----------------------------------------------------------------------------- VALIDAÇÃO
def abrir_planilha():
    if not os.path.exists(C.PLANILHA):
        raise ErroAmigavel(
            "Não foi localizada a planilha Receita.xlsx.",
            "Coloque o arquivo chamado exatamente 'Receita.xlsx' dentro da pasta 'dados'. "
            "Há um modelo pronto em 'exemplos/Receita_modelo.xlsx'.")
    # arquivo aberto no Excel gera trava/erro de leitura
    try:
        import openpyxl
        wb = openpyxl.load_workbook(C.PLANILHA, data_only=True)
        return wb
    except PermissionError:
        raise ErroAmigavel(
            "A planilha Receita.xlsx parece estar ABERTA no Excel.",
            "Feche o arquivo no Excel e dê dois cliques em Atualizar.bat novamente.")
    except Exception as e:
        raise ErroAmigavel(
            "Não consegui ler a planilha Receita.xlsx (arquivo corrompido ou formato inválido).",
            "Abra a planilha no Excel, confira se ela abre normalmente e salve como .xlsx. Detalhe técnico: %s" % e)

def validar(wb):
    erros = []
    # 1) abas e colunas obrigatórias
    for aba, cols in C.ABAS_OBRIGATORIAS.items():
        if aba not in wb.sheetnames:
            erros.append("A aba '%s' não existe na planilha." % aba)
            continue
        ws = wb[aba]
        cab = [str(c.value).strip() if c.value is not None else "" for c in ws[1]]
        for col in cols:
            if col not in cab:
                erros.append("Na aba '%s', a coluna '%s' não existe." % (aba, col))
    if erros:
        raise ErroAmigavel("A planilha não está no formato esperado:\n  - " + "\n  - ".join(erros),
                            "Use como base o modelo 'exemplos/Receita_modelo.xlsx' (mesmas abas e colunas).")

    # 2) conteúdo da aba Arrecadacao_Mensal (tipos, meses, anos, nulos, duplicatas)
    ws = wb["Arrecadacao_Mensal"]
    cab = [str(c.value).strip() for c in ws[1]]
    idx = {c: cab.index(c) for c in C.ABAS_OBRIGATORIAS["Arrecadacao_Mensal"]}
    vistos = set(); avisos = []
    linhas = list(ws.iter_rows(min_row=2, values_only=True))
    if not linhas:
        raise ErroAmigavel("A aba 'Arrecadacao_Mensal' está vazia.",
                            "Preencha pelo menos um tributo, ano e mês com os valores arrecadados.")
    for n, row in enumerate(linhas, start=2):
        if all(v is None for v in row):
            continue
        trib = row[idx["Tributo"]]
        try:
            ano = int(row[idx["Ano"]]); mes = int(row[idx["Mes"]])
        except (TypeError, ValueError):
            erros.append("Linha %d: Ano e Mês precisam ser números." % n); continue
        if trib is None or str(trib).strip() == "":
            erros.append("Linha %d: o Tributo está em branco." % n)
        if mes not in C.MESES_VALIDOS:
            erros.append("Linha %d: mês inválido (%s). Use de 1 a 12." % (n, mes))
        if not (C.ANO_MIN <= ano <= C.ANO_MAX):
            erros.append("Linha %d: ano fora da faixa (%s)." % (n, ano))
        for campo in ("Bruto", "Liquido"):
            v = row[idx[campo]]
            if v is None:
                avisos.append("Linha %d: '%s' vazio — considerado 0,00." % (n, campo))
            elif not isinstance(v, (int, float)):
                erros.append("Linha %d: '%s' precisa ser número (encontrado '%s')." % (n, campo, v))
        chave = (str(trib).strip().upper(), ano, mes)
        if chave in vistos:
            erros.append("Linha %d: duplicada (%s %s/%s já existe)." % (n, trib, mes, ano))
        vistos.add(chave)

    if erros:
        raise ErroAmigavel("Foram encontrados problemas nos dados:\n  - " + "\n  - ".join(erros[:30]),
                            "Corrija as linhas indicadas na planilha e rode novamente. "
                            "Dica: não deixe meses faltando nem valores em texto.")
    for a in avisos[:30]:
        log(a, "AVISO")
    log("Validação concluída: dados consistentes (%d linhas de arrecadação)." % len(vistos))
    return True

# ----------------------------------------------------------------------------- LEITURA / TRANSFORMAÇÃO
def _num(v):
    try: return float(v)
    except (TypeError, ValueError): return 0.0

def ler_dados(wb):
    """Lê as abas e devolve um dicionário no formato esperado pelo painel (RAP_DATA)."""
    import collections
    # --- Arrecadação mensal por tributo/ano ---
    ws = wb["Arrecadacao_Mensal"]; cab = [str(c.value).strip() for c in ws[1]]
    i = {c: cab.index(c) for c in C.ABAS_OBRIGATORIAS["Arrecadacao_Mensal"]}
    liq = collections.defaultdict(lambda: collections.defaultdict(lambda: [0.0]*12))
    bru = collections.defaultdict(lambda: collections.defaultdict(lambda: [0.0]*12))
    anos = set()
    for row in ws.iter_rows(min_row=2, values_only=True):
        if all(v is None for v in row): continue
        t = str(row[i["Tributo"]]).strip().upper(); ano = str(int(row[i["Ano"]])); mes = int(row[i["Mes"]])
        anos.add(ano)
        liq[ano][t][mes-1] = _num(row[i["Liquido"]])
        bru[ano][t][mes-1] = _num(row[i["Bruto"]])
    anos = sorted(anos)
    ano_atual = anos[-1]
    # nº de meses com dado no ano atual (para recorte do acumulado)
    mesNum = 0
    for t in liq[ano_atual]:
        for m in range(12):
            if liq[ano_atual][t][m] or bru[ano_atual][t][m]:
                mesNum = max(mesNum, m+1)
    mesNum = mesNum or 12
    MESN = ["Jan","Fev","Mar","Abr","Mai","Jun","Jul","Ago","Set","Out","Nov","Dez"]

    # --- Orçamento ---
    orcL = {}; orcB = {}
    ws = wb["Orcamento"]; cab = [str(c.value).strip() for c in ws[1]]
    io = {c: cab.index(c) for c in C.ABAS_OBRIGATORIAS["Orcamento"]}
    for row in ws.iter_rows(min_row=2, values_only=True):
        if all(v is None for v in row): continue
        t = str(row[io["Tributo"]]).strip().upper()
        orcL[t] = _num(row[io["OrcadoLiquido"]]); orcB[t] = _num(row[io["OrcadoBruto"]])

    # --- Repasse (receita apurada por mês de repasse) e Previsto ---
    def ler_serie(aba, colvalor):
        ws = wb[aba]; cab = [str(c.value).strip() for c in ws[1]]
        ix = {c: cab.index(c) for c in C.ABAS_OBRIGATORIAS[aba]}
        d = collections.defaultdict(lambda: [None]*12)
        for row in ws.iter_rows(min_row=2, values_only=True):
            if all(v is None for v in row): continue
            ano = str(int(row[ix["Ano"]])); m = int(row[ix["MesRepasse"]])
            d[ano][m-1] = _num(row[ix[colvalor]])
        return d
    ap = ler_serie("Repasse_Base", "ReceitaApurada")
    prev = ler_serie("Previsto", "Previsto")
    anos_rep = sorted(set(list(ap.keys()) + list(prev.keys())))

    # --- Parâmetros (IPCA etc.) ---
    par = {}
    ws = wb["Parametros"]
    for row in ws.iter_rows(min_row=2, values_only=True):
        if row and row[0] is not None:
            par[str(row[0]).strip()] = row[1]
    ipca12 = _num(par.get("IPCA_12m", 4.72))
    ipca_per = _num(par.get("IPCA_periodo", 3.2))

    # --- Monta RAP_DATA (mesmo formato lido pelo index.html) ---
    TAX = [t for t in C.TRIBUTOS if t in liq.get(ano_atual, {})] or C.TRIBUTOS
    def serie(ano, tab, t): return [round(x,2) for x in (tab.get(ano,{}).get(t,[0]*12))[:mesNum]]
    ano_ant = anos[-2] if len(anos) >= 2 else ano_atual
    base = {
        "periodo": "%s/%s" % (MESN[mesNum-1], ano_atual),
        "mesNum": mesNum,
        "taxes": TAX,
        "meses": MESN[:mesNum],
        "liq": {ano_ant: {t: serie(ano_ant, liq, t) for t in TAX},
                ano_atual: {t: serie(ano_atual, liq, t) for t in TAX}},
        "bru": {ano_ant: {t: serie(ano_ant, bru, t) for t in TAX},
                ano_atual: {t: serie(ano_atual, bru, t) for t in TAX}},
        "orcL": {t: round(orcL.get(t,0),2) for t in TAX},
        "orcB": {t: round(orcB.get(t,0),2) for t in TAX},
        "ipca12": ipca12, "ipca_per": ipca_per,
        "hist": {"anos": [int(a) for a in anos],
                 "serie": {t: [round(sum(bru.get(a,{}).get(t,[0]*12)),2) for a in anos] for t in TAX}},
        "repasse": _monta_repasse(ap, prev, anos_rep),
        "atualizado_em": _agora(),
        "fonte": "Receita.xlsx (COGES/RO) — gerado por atualizar.py",
    }
    return base

def _monta_repasse(ap, prev, anos):
    PFIX = {"TJ":0.1129,"ALE":0.0477,"MP":0.0498,"TCE":0.0254}
    cota_ano = anos[-1] if anos else None
    hist = {"anos": anos, "meses": {}, "tot5": {}, "totExec": {}, "perPoder": {}}
    apd = {}; prevd = {}
    for a in anos:
        coef = C.COEF_LDO.get(a, C.COEF_LDO[max(C.COEF_LDO)])
        vals = [v for v in ap.get(a, []) if v is not None]
        sb = sum(vals)
        pp = {"Executivo": round(sb*coef["EXEC"],2), "TJ": round(sb*PFIX["TJ"],2),
              "ALE": round(sb*PFIX["ALE"],2), "MP": round(sb*PFIX["MP"],2),
              "TCE": round(sb*PFIX["TCE"],2), "DPE": round(sb*coef["DPE"],2)}
        hist["meses"][a] = len(vals); hist["perPoder"][a] = pp
        hist["tot5"][a] = round(pp["TJ"]+pp["ALE"]+pp["MP"]+pp["TCE"]+pp["DPE"],2)
        hist["totExec"][a] = pp["Executivo"]
        apd[a] = [round(v,2) if v is not None else None for v in ap.get(a,[None]*12)]
        prevd[a] = [round(v,2) if v is not None else None for v in prev.get(a,[None]*12)]
    return {"hist": hist, "ap": apd, "prev": prevd, "coef": C.COEF_LDO, "anos": anos, "cotaAno": cota_ano}

# ----------------------------------------------------------------------------- ESCRITA
def gravar_js(base):
    os.makedirs(C.PASTA_JS, exist_ok=True)
    txt = ("/* RAP_dados.js — GERADO automaticamente por atualizar.py em %s. Nao edite a mao. */\n"
           "window.RAP_DATA = %s;\n" % (_agora(), json.dumps(base, ensure_ascii=False)))
    with open(C.SAIDA_JS, "w", encoding="utf-8") as f:
        f.write(txt)
    # cópia para output/ (entrega/distribuição)
    os.makedirs(C.PASTA_OUTPUT, exist_ok=True)
    shutil.copy2(C.SAIDA_JS, os.path.join(C.PASTA_OUTPUT, "RAP_dados.js"))
    log("Painel atualizado: %s" % os.path.relpath(C.SAIDA_JS, C.RAIZ))

# ----------------------------------------------------------------------------- MAIN
def main():
    log("="*70)
    log("RAP — Receita Analytics Preditiva  |  versao %s" % C.VERSAO)
    log("Iniciando atualizacao automatica…")
    try:
        checar_dependencias()
        wb = abrir_planilha()
        validar(wb)
        fazer_backup()
        base = ler_dados(wb)
        gravar_js(base)
        log("CONCLUIDO COM SUCESSO. Abra html/index.html para visualizar.", "OK")
        log("Periodo de referencia: %s  |  Tributos: %s" % (base["periodo"], ", ".join(base["taxes"])))
        return 0
    except ErroAmigavel as e:
        log("NAO FOI POSSIVEL ATUALIZAR.", "ERRO")
        log("PROBLEMA: %s" % e.problema, "ERRO")
        log("COMO CORRIGIR: %s" % e.como_corrigir, "ERRO")
        return 1
    except Exception as e:
        log("ERRO INESPERADO: %s" % e, "ERRO")
        log(traceback.format_exc(), "ERRO")
        log("Envie o arquivo de log (pasta 'logs') ao responsavel tecnico.", "ERRO")
        return 2

if __name__ == "__main__":
    cod = main()
    # Em duplo-clique (Windows) a janela fecha sozinha; o .bat dá o "pause".
    sys.exit(cod)
