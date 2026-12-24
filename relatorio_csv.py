import csv


def celula(valor):
    """Mantém texto com aparência de fórmula como texto em planilhas."""
    if isinstance(valor, str) and valor.lstrip().startswith(("=", "+", "-", "@")):
        return "'" + valor
    return valor


def linhas(relatorio, *, incluir_links=True):
    linha = (relatorio["fonte"], relatorio["duracao_segundos"], relatorio["base_segundos"],
             relatorio["diferenca_segundos"], relatorio["distancia_metros"])
    if incluir_links:
        linha += (relatorio["google_maps"],)
    if "atribuicao" in relatorio:
        linha += (relatorio["atribuicao"],)
    yield linha


def escrever_csv(relatorio, destino, *, incluir_links=True):
    escritor = csv.writer(destino, delimiter=";", quoting=csv.QUOTE_ALL, lineterminator="\n")
    cabecalho = ('fonte', 'duracao_segundos', 'base_segundos', 'diferenca_segundos', 'distancia_metros')
    if incluir_links:
        cabecalho += ("google_maps",)
    if "atribuicao" in relatorio:
        cabecalho += ("atribuicao",)
    escritor.writerow(cabecalho)
    for linha in linhas(relatorio, incluir_links=incluir_links):
        escritor.writerow([celula(valor) for valor in linha])
