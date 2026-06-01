import random
import datetime
import statistics
import locale

try:
    locale.setlocale(locale.LC_ALL, 'pt_BR.UTF-8')
except:
    try:
        locale.setlocale(locale.LC_ALL, 'Portuguese_Brazil.1252')
    except:
        locale.setlocale(locale.LC_ALL, '')

def formatar_moeda(valor):
    try:
        return locale.currency(valor, grouping=True)
    except:
        return f"R$ {valor:,.2f}".replace(",", "X").replace(".", ",").replace("X", ".")

def converter_taxa(taxa_anual_percentual):
    taxa_anual = taxa_anual_percentual / 100
    taxa_mensal = (1 + taxa_anual) ** (1 / 12) - 1
    return taxa_mensal

def validar_entradas(capital, aporte, prazo):
    if capital <= 0:
        print("ERRO: O capital inicial deve ser um valor positivo.")
        return False
    if aporte < 0:
        print("ERRO: O aporte mensal não pode ser negativo.")
        return False
    if prazo <= 0:
        print("ERRO: O prazo deve ser um valor positivo.")
        return False
    return True

def calcular_aliquota_ir(prazo_meses):
    prazo_dias = prazo_meses * 30
    if prazo_dias <= 180:
        return 0.225
    elif prazo_dias <= 360:
        return 0.20
    elif prazo_dias <= 720:
        return 0.175
    else:
        return 0.15

def calcular_montante_composto(capital, aporte, taxa_mensal, meses):
    montante_capital = capital * (1 + taxa_mensal) ** meses
    if taxa_mensal == 0:
        montante_aportes = aporte * meses
    else:
        montante_aportes = aporte * (((1 + taxa_mensal) ** meses - 1) / taxa_mensal)
    return montante_capital + montante_aportes

def calcular_cdb(capital, aporte, prazo, cdi_anual, percentual_cdb):
    taxa_cdi_mensal = converter_taxa(cdi_anual)
    taxa_cdb_mensal = taxa_cdi_mensal * (percentual_cdb / 100)
    total_investido = capital + aporte * prazo
    bruto = calcular_montante_composto(capital, aporte, taxa_cdb_mensal, prazo)
    lucro = bruto - total_investido
    aliquota = calcular_aliquota_ir(prazo)
    ir = lucro * aliquota
    liquido = bruto - ir
    return liquido

def calcular_lci(capital, aporte, prazo, cdi_anual, percentual_lci):
    taxa_cdi_mensal = converter_taxa(cdi_anual)
    taxa_lci_mensal = taxa_cdi_mensal * (percentual_lci / 100)
    liquido = calcular_montante_composto(capital, aporte, taxa_lci_mensal, prazo)
    return liquido

def calcular_poupanca(capital, aporte, prazo):
    taxa_mensal = 0.005
    liquido = calcular_montante_composto(capital, aporte, taxa_mensal, prazo)
    return liquido

def calcular_fii(capital, aporte, prazo, rentabilidade_mensal_percentual):
    taxa_mensal = rentabilidade_mensal_percentual / 100
    base = calcular_montante_composto(capital, aporte, taxa_mensal, prazo)

    cenarios = [base * (1 + random.uniform(-0.03, 0.03)) for _ in range(5)]

    media   = statistics.mean(cenarios)
    mediana = statistics.median(cenarios)
    desvio  = statistics.stdev(cenarios)

    return media, mediana, desvio

def calcular_data_resgate(prazo_meses):
    hoje = datetime.date.today()
    dias_totais = prazo_meses * 30
    data_resgate = hoje + datetime.timedelta(days=dias_totais)
    return hoje, data_resgate

def gerar_barra(valor, maior_valor):
    blocos = round((valor / maior_valor) * 50)
    blocos = max(1, blocos)
    return '█' * blocos

def gerar_relatorio(capital, aporte, prazo, cdi_anual, perc_cdb, perc_lci,
                    rent_fii, meta, valor_cdb, valor_lci, valor_poupanca,
                    fii_media, fii_mediana, fii_desvio):
    hoje, data_resgate = calcular_data_resgate(prazo)
    total_investido = capital + aporte * prazo

    maior_valor = max(valor_cdb, valor_lci, valor_poupanca, fii_media)

    barra_cdb      = gerar_barra(valor_cdb,      maior_valor)
    barra_lci      = gerar_barra(valor_lci,      maior_valor)
    barra_poupanca = gerar_barra(valor_poupanca, maior_valor)
    barra_fii      = gerar_barra(fii_media,      maior_valor)

    meta_atingida = "Sim" if maior_valor >= meta else "Não"

    melhor_nome  = "CDB"
    melhor_valor = valor_cdb
    if valor_lci > melhor_valor:
        melhor_nome, melhor_valor = "LCI/LCA", valor_lci
    if valor_poupanca > melhor_valor:
        melhor_nome, melhor_valor = "Poupança", valor_poupanca
    if fii_media > melhor_valor:
        melhor_nome, melhor_valor = "FII (Média)", fii_media

    separador = "=" * 50
    tracejado = "-" * 50

    print(separador)
    print(f"RELATÓRIO PYINVEST - {hoje.strftime('%d/%m/%Y')}")
    print(f"Data estimada de resgate: {data_resgate.strftime('%d/%m/%Y')}")
    print(f"Total investido: {formatar_moeda(total_investido)}")
    print(tracejado)
    print(f"{'CDB':<12}: {formatar_moeda(valor_cdb)}")
    print(f"{'Gráfico':<12}: {barra_cdb}")
    print(f"{'LCI/LCA':<12}: {formatar_moeda(valor_lci)}")
    print(f"{'Gráfico':<12}: {barra_lci}")
    print(f"{'Poupança':<12}: {formatar_moeda(valor_poupanca)}")
    print(f"{'Gráfico':<12}: {barra_poupanca}")
    print(f"{'FII (Média)':<12}: {formatar_moeda(fii_media)}")
    print(f"{'Gráfico':<12}: {barra_fii}")
    print(tracejado)
    print(f"Estatísticas FII (Mediana): {formatar_moeda(fii_mediana)}")
    print(f"Desvio Padrão FII: {formatar_moeda(fii_desvio)}")
    print(f"Meta atingida? {meta_atingida}")
    print()
    print(f"Melhor opção: {melhor_nome} com {formatar_moeda(melhor_valor)}")

def main():
    print("=" * 20 + " PYINVEST " + "=" * 20)

    capital  = float(input("Capital Inicial (R$): "))
    aporte   = float(input("Aporte Mensal (R$): "))
    prazo    = int(input("Prazo (meses): "))
    cdi      = float(input("CDI Anual (%): "))
    perc_cdb = float(input("Percentual CDI no CDB (%): "))
    perc_lci = float(input("Percentual CDI na LCI (%): "))
    rent_fii = float(input("Rentabilidade FII (%): "))
    meta     = float(input("Meta Financeira (R$): "))

    if not validar_entradas(capital, aporte, prazo):
        return

    valor_cdb      = calcular_cdb(capital, aporte, prazo, cdi, perc_cdb)
    valor_lci      = calcular_lci(capital, aporte, prazo, cdi, perc_lci)
    valor_poupanca = calcular_poupanca(capital, aporte, prazo)
    fii_media, fii_mediana, fii_desvio = calcular_fii(capital, aporte, prazo, rent_fii)

    gerar_relatorio(capital, aporte, prazo, cdi, perc_cdb, perc_lci,
                    rent_fii, meta, valor_cdb, valor_lci, valor_poupanca,
                    fii_media, fii_mediana, fii_desvio)

main()