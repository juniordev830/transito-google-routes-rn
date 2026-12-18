# Estimativas de trânsito com Google Routes

**Navegação** · [Rodar](#rodar) · [Uso](#uso) · [Google Maps](#google-maps) · [Código e estudo](docs/ENGENHARIA_REVERSA.md)

Consulte durações de carro com e sem influência do trânsito e compare as estimativas.

<!-- mapa-arquitetura: referencia-2026-12-17 -->
## Mapa da arquitetura

O exemplo usa estimativas fictícias. A consulta externa só ocorre quando a fonte `google` é escolhida; gerar o link do Maps não faz essa consulta.

```mermaid
flowchart TD
  subgraph MAPA["Fluxo do projeto"]
    A("Entrada JSON ou stdin<br/>app.py")
    B("Validação e seleção da fonte<br/>app.py")
    C("Estimativas fictícias<br/>app.py")
    D("Google Routes API opcional<br/>consulta_google em app.py")
    E("Relatório e link Maps<br/>run em app.py")
    F("Exportação CSV<br/>relatorio_csv.py")
    A -->|"lê"| B
    B -->|"usa modo demonstração"| C
    B -->|"consulta no modo Google"| D
    C -->|"fornece estimativas"| E
    D -->|"retorna durações"| E
    E -->|"exporta sob demanda"| F
  end
  classDef componente fill:#f1f3ff,stroke:#8b80ad,color:#222440;
  classDef resultado fill:#e6f4ea,stroke:#82a993,color:#20362b;
  class A,B,C,D componente;
  class E,F resultado;
  style MAPA fill:#e4e8fb,stroke:#9b8cba,color:#232642;
```

Código e referência: [`app.py`](app.py) · [`relatorio_csv.py`](relatorio_csv.py) · [`docs/PRIVACIDADE_LOCALIZACAO.md`](docs/PRIVACIDADE_LOCALIZACAO.md).

## Rodar

Python 3.10 ou mais recente. Cada execução lê um JSON local e imprime outro JSON no terminal.

```bash
python app.py exemplo.json
python -m unittest -v
```

## Uso

O exemplo roda com dados fictícios no modo `demonstracao`. Para dados do Google, altere `fonte` para `google`, habilite [Routes API](https://developers.google.com/maps/documentation/routes/reference/rest/v2/TopLevel/computeRoutes) com faturamento e configure a variável de ambiente `GOOGLE_MAPS_API_KEY`. No modo Google, o programa valida a entrada e o tamanho do link antes de enviar uma única consulta por execução válida. O relatório usa a diferença entre `duration` e `staticDuration` e indica quando o serviço devolve uma alternativa de cálculo em `fallbackInfo`.

O arquivo de exemplo demonstra o formato da resposta. A integração usa a rede apenas no modo `google`.

## Google Maps

Os links seguem a documentação de [Maps URLs](https://developers.google.com/maps/documentation/urls/get-started) e abrem o app ou site sem chave. Confira no Maps a rota oferecida, a cobertura de transporte e as condições do momento. Os valores numéricos no arquivo de exemplo são demonstrações.

## Estado do projeto

Versão inicial funcional por linha de comando, sem interface web. Usa apenas a biblioteca padrão do Python. Os testes executam os exemplos e verificam as regras do projeto.

## Exportação para planilha

Use `python app.py exemplo.json --csv > relatorio.csv` para exportar a duração, a distância e o efeito do trânsito. O CSV usa ponto e vírgula, conserva a ordem do relatório e inclui o cabeçalho mesmo quando a seleção está vazia. O JSON continua sendo a saída padrão.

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
