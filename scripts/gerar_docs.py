# -*- coding: utf-8 -*-
"""Gera os documentos oficiais do RAP (Memorando, Manuais, README)."""
import os
from docx import Document
from docx.shared import Pt, RGBColor, Inches
from docx.enum.text import WD_ALIGN_PARAGRAPH
NAVY=RGBColor(0x1F,0x3A,0x6E); GOLD=RGBColor(0xB8,0x89,0x3A); GREY=RGBColor(0x6B,0x7A,0x90)
RAIZ=os.path.dirname(os.path.dirname(os.path.abspath(__file__)))

def novo():
    d=Document()
    st=d.styles["Normal"]; st.font.name="Calibri"; st.font.size=Pt(11)
    return d
def titulo(d,txt,sub=None):
    p=d.add_paragraph(); p.alignment=WD_ALIGN_PARAGRAPH.CENTER
    r=p.add_run("ESTADO DE RONDÔNIA\nCONTABILIDADE GERAL DO ESTADO — COGES"); r.bold=True; r.font.size=Pt(11); r.font.color.rgb=NAVY
    h=d.add_heading(txt,level=0)
    for r in h.runs: r.font.color.rgb=NAVY
    if sub:
        p=d.add_paragraph(); p.alignment=WD_ALIGN_PARAGRAPH.CENTER
        r=p.add_run(sub); r.italic=True; r.font.color.rgb=GREY
    d.add_paragraph()
def h1(d,t):
    h=d.add_heading(t,level=1)
    for r in h.runs: r.font.color.rgb=NAVY
def h2(d,t):
    h=d.add_heading(t,level=2)
    for r in h.runs: r.font.color.rgb=GOLD
def par(d,t): d.add_paragraph(t)
def b(d,itens):
    for it in itens: d.add_paragraph(str(it),style="List Bullet")
def n(d,itens):
    for it in itens: d.add_paragraph(str(it),style="List Number")
def rodape(d):
    d.add_paragraph()
    p=d.add_paragraph(); r=p.add_run("RAP — Receita Analytics Preditiva · COGES/RO · v1.0.0"); r.font.size=Pt(8); r.font.color.rgb=GREY

# ============================================================ 1) MEMORANDO
d=novo(); titulo(d,"Memorando de Implantação","Sistema RAP — Receita Analytics Preditiva")
par(d,"Memorando nº 001/2026 — Diretoria Central de Contabilidade.")
h1(d,"1. Objetivo")
par(d,"Implantar o sistema RAP (Receita Analytics Preditiva), painel de inteligência fiscal da arrecadação estadual e dos repasses duodecimais aos Poderes, permitindo que a atualização seja feita por qualquer servidor mediante a simples substituição de uma planilha Excel, sem necessidade de conhecimento em programação.")
h1(d,"2. Escopo")
b(d,["Acompanhamento mensal da arrecadação (ICMS, IPVA, ITCMD, IRRF, FPE e demais).",
     "Repasses aos Poderes (IN 48/2016-TCE/RO), conciliação com Ordens Bancárias e excesso de arrecadação (Art. 137-A).",
     "Séries históricas 2021–2026, indicadores, gráficos, rankings e comentários técnicos automáticos."])
h1(d,"3. Benefícios")
b(d,["Padronização e tempestividade da informação contábil.",
     "Eliminação de retrabalho e de cálculos manuais.",
     "Trilha de auditoria: backups, logs e rastreabilidade às decisões do TCE-RO e às OBs.",
     "Apoio à decisão do Secretário da Fazenda, do Governador e da Contadoria Geral."])
h1(d,"4. Fluxo Operacional")
n(d,["O servidor substitui a planilha em dados/Receita.xlsx.",
     "Executa Atualizar.bat (duplo clique).",
     "O sistema valida, faz backup e atualiza o painel automaticamente.",
     "O painel é consultado em html/index.html."])
try: d.add_picture(os.path.join(RAIZ,"imagens","fluxograma.png"),width=Inches(4.2))
except Exception: pass
h1(d,"5. Responsabilidades")
b(d,["Contadoria Seccional / servidor designado: manter a planilha Receita.xlsx atualizada e executar a atualização.",
     "Setor de TI: manutenção do ambiente (Python, dependências), backups e segurança.",
     "Diretoria Central de Contabilidade: validação técnico-contábil e homologação dos valores."])
h1(d,"6. Procedimentos")
b(d,["Conferir os dados na planilha com as fontes oficiais (SIGEF, decisões do TCE, Ordens Bancárias).",
     "Executar a atualização mensalmente, após o fechamento da arrecadação.",
     "Arquivar o log do mês e verificar a mensagem 'CONCLUÍDO COM SUCESSO'."])
h1(d,"7. Cronograma")
b(d,["Semana 1: instalação do ambiente (Instalar.bat) e treinamento.",
     "Semana 2: primeira atualização assistida.",
     "A partir do mês seguinte: atualização mensal autônoma pelo servidor."])
h1(d,"8. Treinamento")
par(d,"Treinamento de 1 hora, presencial ou remoto, com base no Manual do Usuário, cobrindo a substituição da planilha, a execução do Atualizar.bat e a leitura do painel.")
h1(d,"9. Requisitos Mínimos")
b(d,["Windows 10 ou superior.","Python 3.11+ (instalação única).","Navegador de internet (Edge, Chrome ou Firefox).","Microsoft Excel ou compatível para editar a planilha."])
h1(d,"10. Plano de Contingência")
b(d,["Erro na atualização: o painel anterior permanece intacto; corrigir a planilha conforme a mensagem e repetir.",
     "Planilha corrompida: restaurar a última cópia da pasta backup/.",
     "Falha do ambiente: reexecutar Instalar.bat; persistindo, acionar a TI com o log do dia."])
h1(d,"11. Responsável Técnico")
par(d,"Diretoria Central de Contabilidade — COGES/RO. Contato institucional do setor de TI para suporte ao ambiente.")
rodape(d); d.save(os.path.join(RAIZ,"Memorando de Implantação.docx"))

# ============================================================ 2) MANUAL DO USUÁRIO
d=novo(); titulo(d,"Manual do Usuário","RAP — passo a passo para servidores (sem conhecimento técnico)")
par(d,"Este manual ensina, do zero, como atualizar o painel da receita. Siga os passos na ordem. Você não precisa saber programar.")
h1(d,"PASSO 1 — Instalar o Python (apenas na 1ª vez)")
n(d,["Abra o navegador e acesse: https://www.python.org/downloads/",
     "Clique no botão amarelo grande 'Download Python 3.x' (versão 3.11 ou superior).",
     "Abra o arquivo baixado (na pasta Downloads).",
     "MUITO IMPORTANTE: na primeira tela, marque a caixinha 'Add Python to PATH' (embaixo).",
     "Clique em 'Install Now' e aguarde. Ao final, clique em 'Close'."])
par(d,"Observação: se o Python já estiver instalado, pode pular este passo.")
h1(d,"PASSO 2 — Preparar o sistema (apenas na 1ª vez)")
n(d,["Abra a pasta 'Projeto Receita Analytics'.",
     "Dê dois cliques em 'Instalar.bat'.",
     "Uma janela preta vai abrir e instalar tudo sozinha. Aguarde a mensagem 'INSTALAÇÃO CONCLUÍDA' e feche."])
par(d,"Se aparecer aviso de que o Python não foi encontrado, refaça o PASSO 1 marcando 'Add Python to PATH'.")
h1(d,"PASSO 3 — Abrir a pasta do projeto")
par(d,"Sempre que for atualizar, abra a pasta 'Projeto Receita Analytics'.")
h1(d,"PASSO 4 — Colocar a planilha atualizada")
n(d,["Entre na subpasta 'dados'.",
     "Apague (ou substitua) o arquivo 'Receita.xlsx' antigo.",
     "Cole a sua planilha nova, com o nome EXATO 'Receita.xlsx'.",
     "Dica: há um modelo em 'exemplos/Receita_modelo.xlsx' com as abas e colunas corretas."])
h1(d,"PASSO 5 — Atualizar o painel")
n(d,["Volte para a pasta principal.",
     "Dê dois cliques em 'Atualizar.bat'.",
     "Aguarde a mensagem verde 'CONCLUÍDO COM SUCESSO'."])
h1(d,"PASSO 6 — Abrir o painel")
n(d,["Entre na pasta 'html'.","Dê dois cliques em 'index.html' (o PORTAL da Central).","Escolha o módulo: RECEITA (RAP) ou DESPESA (SIGEF Analytics).","Em cada painel, use o botão '‹ Central de Riscos' (canto superior) para voltar ao portal."])
h1(d,"PASSO 7 — Em caso de mensagem de erro")
par(d,"O sistema sempre explica o problema e como resolver. Exemplos:")
b(d,["“Não foi localizada a planilha Receita.xlsx.” → coloque o arquivo na pasta 'dados' com esse nome exato.",
     "“A coluna ReceitaApurada não existe.” → use o modelo de 'exemplos' como base.",
     "“O mês de março está ausente.” → preencha o mês que faltou.",
     "“A planilha possui linhas duplicadas.” → apague a repetição.",
     "“A planilha Receita.xlsx está ABERTA no Excel.” → feche o Excel e tente de novo."])
par(d,"Nada é perdido: o painel anterior continua funcionando até a próxima atualização dar certo.")
rodape(d); d.save(os.path.join(RAIZ,"Manual do Usuário.docx"))

# ============================================================ 3) MANUAL TÉCNICO
d=novo(); titulo(d,"Manual Técnico","RAP — documentação para a equipe de TI")
h1(d,"1. Arquitetura")
par(d,"Aplicação local, sem servidor. Um script Python (ETL) lê a planilha-fonte (Excel), valida, transforma e gera um arquivo de dados em JavaScript (RAP_dados.js) consumido por um painel HTML estático (index.html). Não há banco de dados externo nem dependência de internet para uso.")
h1(d,"2. Fluxograma"); 
try: d.add_picture(os.path.join(RAIZ,"imagens","fluxograma.png"),width=Inches(4.0))
except Exception: pass
h1(d,"3. Estrutura de Pastas")
b(d,["atualizar.py — orquestrador do pipeline (validação, backup, ETL, geração do painel).",
     "config.py — caminhos, colunas esperadas, coeficientes da LDO e parâmetros.",
     "dados/Receita.xlsx — planilha-fonte (substituída a cada atualização).",
     "html/ — painel (index.html, css/, js/RAP_dados.js gerado).",
     "backup/ — cópias automáticas da planilha e do RAP_dados.js anteriores.",
     "logs/ — registros datados de cada execução.",
     "output/ — cópia do RAP_dados.js para distribuição.",
     "exemplos/ — modelo da planilha. scripts/ — utilitários. imagens/ — ativos."])
h1(d,"4. Descrição dos Scripts")
b(d,["atualizar.py: funções log(), checar_dependencias(), abrir_planilha(), validar(), fazer_backup(), ler_dados(), gravar_js(), main().",
     "config.py: ABAS_OBRIGATORIAS define o contrato de dados (abas e colunas); COEF_LDO traz os coeficientes por exercício.",
     "scripts/gerar_docs.py: regenera esta documentação."])
h1(d,"5. Dependências")
par(d,"Listadas em requirements.txt (openpyxl, pandas, numpy, XlsxWriter, jinja2, plotly, matplotlib, python-docx, watchdog). Instaladas em ambiente virtual (venv) pelo Instalar.bat.")
h1(d,"6. Manutenção")
b(d,["Mudança de layout da planilha: ajustar ABAS_OBRIGATORIAS em config.py.",
     "Novo exercício/coeficiente: incluir o ano em COEF_LDO.",
     "Atualização das bibliotecas: venv\\Scripts\\python.exe -m pip install -U -r requirements.txt."])
h1(d,"7. Backup")
par(d,"A cada execução, a planilha e o painel anteriores são copiados para backup/ com carimbo de data/hora. Mantêm-se as últimas 60 versões (config.MAX_BACKUPS). Nenhum dado antigo é apagado pelo processo de atualização.")
h1(d,"8. Logs")
par(d,"Cada execução grava em logs/atualizacao_AAAA-MM-DD.log com data, hora, nível (INFO/AVISO/ERRO/OK) e mensagens, inclusive o período de referência e os tributos processados.")
h1(d,"9. Atualizações Futuras")
b(d,["Modo 'pasta vigiada' (watchdog) para atualização ao salvar a planilha.",
     "Exportação automática de PDF do painel.",
     "Publicação opcional em rede interna (intranet)."])
h1(d,"10. Boas Práticas")
b(d,["Não editar manualmente RAP_dados.js (é gerado).",
     "Versionar config.py e os scripts (Git).",
     "Conferir o log após cada atualização.",
     "Manter os backups em unidade segura."])
h1(d,"11. Versionamento")
par(d,"Versão atual 1.0.0. Recomenda-se repositório Git com tags por versão e CHANGELOG. A versão é exibida no log e em config.VERSAO.")
h1(d,"12. Segurança")
b(d,["Aplicação local, sem exposição de rede por padrão.",
     "Dados oficiais; restringir acesso à pasta conforme a política da COGES.",
     "Validação de entrada impede dados inconsistentes; backups garantem reversão.",
     "Sem credenciais embarcadas; sem coleta de dados externos."])
rodape(d); d.save(os.path.join(RAIZ,"Manual Técnico.docx"))

# ============================================================ 4) README
d=novo(); titulo(d,"README — Central de Prevenção de Riscos","Contas de Governo — Receita e Despesa (COGES/RO)")
h1(d,"O que é")
par(d,"Central que reúne dois painéis de prevenção de riscos das contas de governo: RECEITA (RAP — arrecadação e repasses aos Poderes) e DESPESA (SIGEF Analytics — execução, red flags e conformidade). A atualização da Receita é feita substituindo uma planilha Excel, sem programação.")
h1(d,"Início rápido")
n(d,["1ª vez: dê dois cliques em Instalar.bat.",
     "Coloque a planilha em dados/Receita.xlsx (modelo em exemplos/).",
     "Dê dois cliques em Atualizar.bat (atualiza os dados da Receita).",
     "Abra html/index.html — o PORTAL da Central — e escolha Receita ou Despesa.",
     "Para trocar por completo os painéis pela versão mais nova: Sincronizar Painel.bat."])
h1(d,"Documentos")
b(d,["Manual do Usuário — passo a passo para servidores.",
     "Manual Técnico — para a TI.",
     "Memorando de Implantação — ato administrativo."])
h1(d,"Suporte")
par(d,"Em caso de erro, leia a mensagem (sempre explica como corrigir) e consulte a pasta logs/. Persistindo, acione o responsável técnico com o log do dia.")
rodape(d); d.save(os.path.join(RAIZ,"README.docx"))
print("4 documentos .docx criados.")
