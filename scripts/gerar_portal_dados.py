# -*- coding: utf-8 -*-
"""Regera html/js/portal_dados.js a partir do RAP_dados.js (Receita) e do painel de Despesa."""
import os, sys, json, re
sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
import config as C
import atualizar as A

def gerar():
    # Receita (bruto do exercício corrente)
    rec = None; atualizado = "—"
    try:
        js = open(C.SAIDA_JS, encoding="utf-8").read()
        d = json.loads(js[js.index("{"):js.rindex("}")+1])
        bru = list(d.get("bru", {}).values())
        rec = sum(sum(v) for v in bru[-1].values()) if bru else None
        atualizado = d.get("periodo", "—")
    except Exception:
        pass
    # Despesa (do painel despesa.html, se existir)
    emp=liq=pago=None; ugs=0; rf=0; crit=0
    try:
        h = open(C.DESPESA_HTML, encoding="utf-8").read()
        sd = json.loads(re.search(r'window\.SIGEF_DATA\s*=\s*(\{.*?\});', h, re.S).group(1))
        e = sd["exec"][str(sd["periodo"])]; emp,liq,pago = e["empenhado"],e["liquidado"],e["pago"]
        ugs = len(sd.get("porUG", {})); rf = len(sd.get("redflags", []))
        crit = sum(1 for r in sd.get("redflags", []) if r.get("crit") == "Crítico")
    except Exception:
        pass
    # Disponibilidade / Depuração (por UG)
    dep_tot=None; dep_ugs=0; dep_ne=0; fdef=0
    try:
        hd = open(os.path.join(C.PASTA_JS,"disponibilidade_dados.js"), encoding="utf-8").read()
        dd = json.loads(re.search(r'window\.DISP_DATA\s*=\s*(\{.*\});', hd, re.S).group(1))
        dep_tot = dd["depuracao"]["total"]; dep_ugs = dd["depuracao"]["ugs"]; dep_ne = dd["depuracao"]["empenhos"]; fdef = len(dd.get("deficit",[]))
    except Exception:
        pass
    # Duodécimos (repasses aos Poderes) — lê COTA_HIST em receita.html
    duod=None
    try:
        rh=open(C.RECEITA_HTML,encoding="utf-8").read()
        mm=re.search(r'COTA_HIST\s*=\s*(\{.*?\});',rh,re.S)
        ch=json.loads(mm.group(1))
        ap=ch["ap"]["2026"]; coef=ch["coef"]["2026"]
        meses=["Jan","Fev","Mar","Abr","Mai","Jun","Jul","Ago","Set","Out","Nov","Dez"]
        idx=len(ap)-1; base=ap[idx]; mesLbl=meses[idx]+"/2026"
        pods=[("ALE","ALE"),("TJ","TJ"),("MP","MPE"),("TCE","TCE"),("DPE","DPE")]
        linhas=[{"poder":lbl,"coef":coef[k],"valor":round(base*coef[k],2)} for k,lbl in pods]
        totPod=round(sum(l["valor"] for l in linhas),2)
        cpod=sum(coef[k] for k,_ in pods)
        acum=round(sum(a*cpod for a in ap),2)
        duod={"mes":mesLbl,"base":base,"linhas":linhas,"totalPoderes":totPod,
              "execRetido":round(base*coef.get("EXEC",0),2),"acumPoderes":acum,"nMeses":len(ap)}
    except Exception:
        pass
    rp = (emp - pago) if (emp is not None and pago is not None) else None
    PD = {
        "status": {"atualizado": atualizado, "bases": 6, "modulos": 5, "statusTxt": "Atualizado", "ugs": ugs},
        "kpis": [
            {"l":"Receita Arrecadada","v":rec,"s":"exercício corrente (bruta)","c":"navy"},
            {"l":"Repasses aos Poderes","v":(duod["totalPoderes"] if duod else None),"s":("duodécimo "+duod["mes"]+" · acum. ano "+("R$ %.2f bi"%(duod["acumPoderes"]/1e9))) if duod else "base em implantação","c":"gold"},
            {"l":"Despesa Executada (paga)","v":pago,"s":"exercício corrente","c":"navy"},
            {"l":"Restos a Pagar (potencial)","v":rp,"s":"empenhado − pago","c":"gold"},
            {"l":"Empenhos para Depuração","v":dep_tot,"s":(str(dep_ne)+" empenhos · "+str(dep_ugs)+" UGs · "+str(fdef)+" fontes deficitárias") if dep_tot is not None else "base em implantação","c":"red"},
            {"l":"Notas de Inconsistência (NIC)","v":None,"s":"base em implantação","c":"mut"},
            {"l":"Unidades Gestoras Monitoradas","v":ugs,"s":"despesa","c":"navy","int":True},
            {"l":"Indícios em Monitoramento","v":rf,"s":"despesa · red flags","c":"gold","int":True},
            {"l":"Alertas Críticos","v":crit,"s":"prioridade máxima","c":"red","int":True},
        ],
        "duodecimos": duod,
        "contadorias": _CONTADORIAS,
        "alertas": _ALERTAS,
        "busca": ["Unidade Gestora","Credor","Fonte","Conta Contábil","Evento","Empenho","Liquidação","Ordem Bancária","Receita","Processo","Exercício","Município","Servidor","Documento"],
    }
    dest = os.path.join(C.PASTA_JS, "portal_dados.js")
    with open(dest, "w", encoding="utf-8") as f:
        f.write("/* portal_dados.js — GERADO pelo pipeline. window.PORTAL_DATA. */\nwindow.PORTAL_DATA = " + json.dumps(PD, ensure_ascii=False) + ";\n")
    A.log("Portal atualizado: html/js/portal_dados.js")

_CONTADORIAS = [
 {"n":"Contadoria Central de Conciliação Bancária","p":"Painel de Acompanhamento da Receita","ic":"📈","cls":"c1","ind":["Receita arrecadada","Receita prevista","Excesso de arrecadação","Repasses aos Poderes","Conciliações","Ordens Bancárias","Domicílios Bancários","Séries históricas"],"link":"receita.html","status":"ativo"},
 {"n":"Contadoria Central de Prevenção e Riscos das Contas de Governo","p":"Painel de Inteligência da Despesa","ic":"🛡️","cls":"c2","ind":["Empenhos","Liquidação","Pagamentos","Restos a pagar","Disponibilidade financeira","Créditos adicionais","Precatórios","Red flags"],"link":"despesa.html","status":"ativo"},
 {"n":"Central de Prevenção de Riscos das Contas de Governo (CPRCVG)","p":"Monitoramento de Restos a Pagar","ic":"📌","cls":"c2","ind":["Restos a pagar processados","RP não processados","Prescrição / cancelamento","Suporte financeiro","Por UG / fonte","Relatório executivo"],"link":"restos_a_pagar.html","status":"ativo"},
 {"n":"Contadoria Central de Conformidade Contábil","p":"Conformidade e Qualidade da Informação","ic":"✔","cls":"c3","ind":["Saldos alongados","MSC","SICONFI","Plano de contas","Eventos","NIC","Saldos irrisórios","Convênios","Qualidade da informação"],"link":"conformidade.html","status":"ativo"},
 {"n": "Central de Prevenção de Riscos das Contas de Governo (CPRCVG)", "p": "Disponibilidade Financeira", "ic": "🏦", "cls": "c2", "ind": ["Superávit/déficit por fonte", "Empenhos para depuração", "Depuração por UG", "Suficiência de caixa", "Fontes deficitárias", "Lastro dos empenhos"], "link": "disponibilidade.html", "status": "ativo"},
 {"n": "Central de Prevenção de Riscos das Contas de Governo (CPRCVG)", "p": "Despesa sem Prévio Empenho", "ic": "⛔", "cls": "c2", "ind": ["Passivo sem execução orçamentária", "Pagamentos sem empenho prévio", "Liquidação sem empenho", "Por UG / credor / fonte", "Art. 60 da Lei 4.320/64", "Indícios e regularização"], "link": "", "status": "breve"},
 {"n":"Contadoria Central de Análise de Demonstrativos Contábil-Financeiros","p":"Demonstrativos e Consolidação","ic":"📊","cls":"c4","ind":["Balanço Geral","Balanços","Demonstrativos","Patrimônio","Indicadores fiscais","Consolidação"],"link":"","status":"breve"},
 {"n":"Contadoria Central de Atendimento ao Usuário","p":"Atendimento e Cadastros","ic":"👥","cls":"c5","ind":["Usuários","Cadastros","Diárias","Suprimentos de fundos","Credores","Fornecedores","Domicílios bancários","Estatísticas de atendimento"],"link":"","status":"breve"},
]
_ALERTAS = [
 {"nivel":"alto","t":"Disponibilidade: empenhos a liquidar sem lastro financeiro em fontes deficitárias — candidatos à depuração","o":"Disponibilidade Financeira · Depuração por UG"},
 {"nivel":"critico","t":"Despesa: indícios de pagamento superior à liquidação","o":"Inteligência da Despesa · Red Flag"},
 {"nivel":"alto","t":"Despesa: indícios de fracionamento em dispensas de licitação","o":"Inteligência da Despesa · Red Flag"},
 {"nivel":"medio","t":"Receita: ICMS-Comunicação em retração no período","o":"Acompanhamento da Receita · Raio X do ICMS"},
 {"nivel":"info","t":"Repasses de jul–dez/2024 conferidos por OB e ratificados pelo TCE-RO","o":"Acompanhamento da Receita · Conciliação"},
]
if __name__ == "__main__":
    gerar()
