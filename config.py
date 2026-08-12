# -*- coding: utf-8 -*-
"""
config.py — Configuração central do RAP (Receita Analytics Preditiva).
Edite SOMENTE este arquivo se precisar mudar nomes de colunas, caminhos ou parâmetros.
Servidores leigos NÃO precisam alterar nada aqui.
"""
import os

# ===== Caminhos (relativos à pasta do projeto) =====
RAIZ        = os.path.dirname(os.path.abspath(__file__))
PASTA_DADOS = os.path.join(RAIZ, "dados")
PASTA_HTML  = os.path.join(RAIZ, "html")
PASTA_JS    = os.path.join(PASTA_HTML, "js")
PASTA_OUTPUT= os.path.join(RAIZ, "output")
PASTA_BACKUP= os.path.join(RAIZ, "backup")
PASTA_LOGS  = os.path.join(RAIZ, "logs")
PASTA_BANCO = os.path.join(RAIZ, "banco")
PASTA_EXEMPLOS = os.path.join(RAIZ, "exemplos")

# Planilha-fonte: o servidor SEMPRE substitui este arquivo
PLANILHA = os.path.join(PASTA_DADOS, "Receita.xlsx")

# Saída para o dashboard (lido pelo index.html)
SAIDA_JS = os.path.join(PASTA_JS, "RAP_dados.js")

# ===== Estrutura esperada da planilha Receita.xlsx =====
# Cada chave é o nome da ABA; o valor são as COLUNAS obrigatórias.
ABAS_OBRIGATORIAS = {
    "Arrecadacao_Mensal": ["Tributo", "Ano", "Mes", "Bruto", "Liquido"],
    "Repasse_Base":       ["Ano", "MesRepasse", "ReceitaApurada"],
    "Previsto":           ["Ano", "MesRepasse", "Previsto"],
    "Orcamento":          ["Tributo", "OrcadoLiquido", "OrcadoBruto"],
    "Parametros":         ["Chave", "Valor"],
}

# Tributos aceitos (a planilha pode trazer um subconjunto)
TRIBUTOS = ["ICMS", "IPVA", "ITCMD", "IRRF", "FPE"]

# Meses válidos (1 a 12)
MESES_VALIDOS = list(range(1, 13))

# Anos válidos (faixa de segurança)
ANO_MIN, ANO_MAX = 2018, 2035

# Coeficientes da LDO por exercício (participação de cada Poder no duodécimo)
COEF_LDO = {
    "2021": {"EXEC": 0.7495, "TJ": 0.1129, "ALE": 0.0477, "MP": 0.0498, "TCE": 0.0254, "DPE": 0.0147},
    "2022": {"EXEC": 0.7495, "TJ": 0.1129, "ALE": 0.0477, "MP": 0.0498, "TCE": 0.0254, "DPE": 0.0147},
    "2023": {"EXEC": 0.7495, "TJ": 0.1129, "ALE": 0.0477, "MP": 0.0498, "TCE": 0.0254, "DPE": 0.0147},
    "2024": {"EXEC": 0.7495, "TJ": 0.1129, "ALE": 0.0477, "MP": 0.0498, "TCE": 0.0254, "DPE": 0.0147},
    "2025": {"EXEC": 0.7495, "TJ": 0.1129, "ALE": 0.0477, "MP": 0.0498, "TCE": 0.0254, "DPE": 0.0147},
    "2026": {"EXEC": 0.7489, "TJ": 0.1129, "ALE": 0.0477, "MP": 0.0498, "TCE": 0.0254, "DPE": 0.0153},
}

# Quantos backups manter (os mais antigos são removidos)
MAX_BACKUPS = 60

VERSAO = "1.0.0"

# ===== Sincronização do painel =====
# Caminho do dashboard "mestre" (RAP_Dashboard_COGES.html) a ser copiado para html/index.html.
# Por padrão procura na pasta acima do projeto; pode ser sobrescrito passando o caminho como
# argumento:  python scripts\sincronizar_painel.py "C:\caminho\RAP_Dashboard_COGES.html"

# ===== Sincronização dos painéis (Central de Prevenção de Riscos) =====
# Dashboards "mestres" a serem copiados para dentro de html/.
# Padrão: pasta acima do projeto. Podem ser sobrescritos por argumento.
PAINEL_FONTE         = os.path.normpath(os.path.join(RAIZ, "..", "RAP_Dashboard_COGES.html"))      # Receita (RAP)
PAINEL_DESPESA_FONTE = os.path.normpath(os.path.join(RAIZ, "..", "SIGEF_Despesa_Dashboard.html"))  # Despesa (SIGEF)
RECEITA_HTML = os.path.join(PASTA_HTML, "receita.html")
DESPESA_HTML = os.path.join(PASTA_HTML, "despesa.html")
INDEX_HTML   = os.path.join(PASTA_HTML, "index.html")  # portal da Central (não é sobrescrito pela sincronização)
