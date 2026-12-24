# Estimativas de trânsito com Google Routes

**Navegação** · [Rodar](#rodar) · [Uso](#uso) · [Google Maps](#google-maps) · [Código e estudo](docs/ENGENHARIA_REVERSA.md)

Consulte durações de carro com e sem influência do trânsito e compare as estimativas.

<!-- mapa-arquitetura: referencia-2026-12-17 -->
## Mapa da arquitetura

O exemplo usa estimativas fictícias. A consulta externa exige fonte `google` e autorização explícita do operador (`--permitir-google`); gerar o link do Maps não faz essa consulta.

```mermaid
flowchart TD
  subgraph MAPA["Fluxo do projeto"]
    A("Entrada JSON UTF-8 ou stdin<br/>abrir_entrada_regular em app.py")
    B("Validação e seleção da fonte<br/>app.py")
    C("Estimativas fictícias<br/>app.py")
    D("Google Routes API opcional<br/>consulta_google em app.py")
    E("Métricas e resumo opcional<br/>run em app.py")
    F("Exportação CSV<br/>relatorio_csv.py")
    A -->|"lê"| B
    B -->|"usa modo demonstração"| C
    B -->|"somente com autorização CLI"| D
    C -->|"fornece estimativas"| E
    D -->|"valida resposta JSON"| E
    E -->|"exporta sob demanda"| F
  end
  classDef componente fill:#f1f3ff,stroke:#8b80ad,color:#222440;
  classDef resultado fill:#e6f4ea,stroke:#82a993,color:#20362b;
  class A,B,C,D componente;
  class E,F resultado;
  style MAPA fill:#e4e8fb,stroke:#9b8cba,color:#232642;
  linkStyle default stroke:#51466e,stroke-width:2px;
```

Código e referência: [`app.py`](app.py) · [`relatorio_csv.py`](relatorio_csv.py) · [`docs/PRIVACIDADE_LOCALIZACAO.md`](docs/PRIVACIDADE_LOCALIZACAO.md).

## Rodar

Python 3.10 ou mais recente. Cada execução lê um JSON local e imprime outro JSON no terminal.

```bash
python app.py exemplo.json
python -m unittest -v
```

## Uso

O exemplo roda com dados fictícios no modo `demonstracao`. Para dados do Google, altere `fonte` para `google`, habilite [Routes API](https://developers.google.com/maps/documentation/routes/reference/rest/v2/TopLevel/computeRoutes) com faturamento e configure a variável de ambiente `GOOGLE_MAPS_API_KEY`. Execute então `python app.py SEU_ARQUIVO.json --permitir-google` para autorizar envio de endereços e eventual cobrança. O programa valida a entrada e o tamanho do link antes de enviar uma única consulta por execução válida, sem redirecionamentos. O relatório usa a diferença entre `duration` e `staticDuration` e indica quando o serviço devolve uma alternativa de cálculo em `fallbackInfo`.

O arquivo de exemplo demonstra o formato da resposta. A integração usa a rede apenas no modo `google` com autorização explícita.

## Google Maps

Os links seguem a documentação de [Maps URLs](https://developers.google.com/maps/documentation/urls/get-started) e abrem o app ou site sem chave. Confira no Maps a rota oferecida, a cobertura de transporte e as condições do momento. Os valores numéricos no arquivo de exemplo são demonstrações.

## Estado do projeto

Versão 1.0.0 da CLI de código-fonte para Linux, sem interface web. O modo demonstração foi validado de ponta a ponta; a integração real com Google permanece pendente de teste autorizado. Usa apenas a biblioteca padrão do Python. Os testes executam os exemplos e verificam as regras do projeto.

## Exportação para planilha

Use `python app.py exemplo.json --csv > relatorio.csv` para exportar a duração, a distância e o efeito do trânsito. O CSV usa ponto e vírgula, conserva a ordem do relatório e inclui o cabeçalho mesmo quando a seleção está vazia. O JSON continua sendo a saída padrão.

Para compartilhar apenas métricas, rode `python app.py exemplo.json --resumo` ou
`python app.py exemplo.json --resumo --csv`. O resumo omite o link de mapa e,
em JSON, substitui os detalhes de `fallbackInfo` por um booleano indicando
se houve informação de cálculo alternativo. O CSV omite a coluna de link.
Não altera o arquivo original. **No modo google, os endereços continuam sendo
enviados para o provedor**, com eventual faturamento; `--resumo` não é um modo
offline. Para validar sem rede, use a fonte `demonstracao`.

Respostas malformadas, chaves duplicadas, valores não finitos ou Unicode
inválido são recusados antes da exportação, sem exibir o corpo do provedor.
A entrada UTF-8 por caminho deve ser um arquivo regular de até 1 MB, sem link simbólico final; pipes nomeados são
recusados sem aguardar um escritor. Para entrada por pipe, use `-`.

Também é possível encadear a ferramenta com outro comando usando `-` como entrada. Exemplo em um terminal Bash:

```bash
cat exemplo.json | python app.py -
```

Arquivos e entrada padrão JSON são limitados a 1 MB (1.000.000 bytes). Conteúdos maiores são rejeitados antes de consultar o Google Routes ou processar dados de demonstração.


## Novo recurso

Com `diagnostico: true`, inclui duração e base em minutos e variação percentual relativa à duração estática retornada pelo provedor. Se a base for zero ou a razão não representável, o percentual é nulo. Não cria estimativas próprias.

## Código e roteiro de estudo

Como testar a interpretação das respostas sem depender da API externa ou de uma credencial? O [guia de engenharia reversa](docs/ENGENHARIA_REVERSA.md) reúne o mapa dos módulos e uma pergunta técnica baseada no projeto.

Mantido por [João Junior](https://github.com/juniordev830).

## Privacidade das rotas

Consulte [tratamento de localização](docs/PRIVACIDADE_LOCALIZACAO.md) antes de usar endereços reais ou publicar relatórios.


## Distribuição de código-fonte e reversão

A licença MIT existente cobre o código e documentos autorais, não os serviços,
marcas ou resultados do Google Maps. O exemplo contém valores fictícios, não
uma resposta obtida da API. A ferramenta não inclui Python nem bibliotecas
externas. Gere o pacote de fonte em Linux com Python 3.10 ou superior:

```bash
python scripts/package_source.py
python scripts/package_source.py transito-google-routes-rn-1.0.0.zip
```

A primeira execução confere dois ZIPs idênticos, executa testes em uma extração
limpa, valida JSON, CSV, resumo, SHA-256 da entrada e mede a mediana de cinco
execuções da CLI (1.024, 100.000 e 1.000.000 bytes). Não distribua arquivos
locais, credenciais ou respostas reais. Para reverter, extraia a versão anterior
em diretório separado; o programa não grava os dados e não exige migrações.
Redirecionamentos de shell podem truncar o destino antes da execução:
nunca use a entrada como destino de saída.

## Restrições do provedor

No modo Google, os relatórios JSON e CSV identificam a atribuição Google Maps.
Os arquivos CSV deste modo têm a coluna adicional `atribuicao`. Consulte
[políticas e atribuições Routes API](https://developers.google.com/maps/documentation/routes/policies)
e os termos contratuais aplicáveis antes de exibir, persistir, comercializar ou
redistribuir resultados reais. Não arquive ou reutilize dados do serviço sem
permissão específica; o resumo não remove tais restrições. A validação local
não confirma cobrança, cobertura, disponibilidade, finalidade contratual ou
conformidade de uma implantação externa. Não há chamadas reais nos testes.
