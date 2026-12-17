# Estimativas de trânsito com Google Routes

**Navegação** · [Rodar](#rodar) · [Uso](#uso) · [Google Maps](#google-maps) · [Código e estudo](docs/ENGENHARIA_REVERSA.md)

Consulte durações de carro com e sem influência do trânsito e compare as estimativas.

## Arquitetura e GitDiagram

<!-- gitdiagram:inicio -->
[![GitDiagram — arquitetura interativa](https://gitdiagram.com/juniordev830/transito-google-routes-rn/diagram.png)](https://gitdiagram.com/juniordev830/transito-google-routes-rn)

[Explorar arquitetura interativa no GitDiagram](https://gitdiagram.com/juniordev830/transito-google-routes-rn). A imagem acompanha a versão gerada no serviço; o Mermaid abaixo mantém um mapa local versionado.
<!-- gitdiagram:fim -->

```mermaid
%%{init: {"theme":"base","themeVariables":{"primaryTextColor":"#17243b","lineColor":"#8a72aa","edgeLabelBackground":"#f4f0fa","tertiaryTextColor":"#17243b"},"flowchart":{"curve":"basis","nodeSpacing":24,"rankSpacing":36}}}%%
flowchart TD
    subgraph A["ENTRADA E VALIDAÇÃO"]
      Input["JSON local ou stdin"] --> CLI["CLI · app.py"]
      CLI --> Mode{"Fonte selecionada"}
    end
    subgraph B["ESTIMATIVAS"]
      Mode -->|demonstração| Demo["Dados fictícios"]
      Mode -->|google| Google["Google Routes API"]
      Demo --> Report["Relatório de duração e trânsito"]
      Google --> Report
    end
    subgraph C["SAÍDAS"]
      Report --> JSON["JSON no terminal"]
      Report --> CSV["Exportação CSV"]
      Report --> Maps["Link Google Maps"]
    end
    classDef blue fill:#e5edff,stroke:#7893c0,color:#17243b
    classDef green fill:#e1f2e8,stroke:#6a9c80,color:#17243b
    classDef peach fill:#faeadb,stroke:#b18b67,color:#17243b
    classDef rose fill:#f6e2ee,stroke:#b483a4,color:#17243b
    class Input,CLI,Mode blue
    class Demo,Google,Report green
    class JSON,CSV,Maps peach
    style A fill:#dce7fa,stroke:#7893c0,color:#17243b
    style B fill:#dceee5,stroke:#6a9c80,color:#17243b
    style C fill:#f5e6d9,stroke:#b18b67,color:#17243b
```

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
