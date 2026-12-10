# Revisão da branch de regiões e período

Escopo: `feat/filtro-regioes-e-periodo`, originalmente em `d940980`.
A main local foi atualizada para `019f972` antes da revisão. Não houve merge
das branches nem alteração da aplicação original em `app/`.

## Problemas corrigidos

- Datas invertidas eram trocadas silenciosamente, produzindo números para um
  intervalo diferente do exibido nos controles. Agora o painel avisa e não
  apresenta métricas até que o intervalo seja válido.
- Mudar a área podia manter um cargo da área anterior na primeira atualização.
  A mudança de área agora limpa o cargo no callback, antes de calcular o recorte.
- O filtro de datas descartava percentis exatos já calculados para o intervalo
  inteiro, ano e acumulados disponíveis. Para Brasil, Nordeste e UF, esses
  intervalos voltaram a usar a distribuição exata do pacote. Não há média de
  percentis mensais.
- Para intervalos arbitrários e regiões sem distribuição conjunta pronta, a
  faixa entre medianas permanece explicitamente identificada como variação
  mensal ou estado × mês. Não é apresentada como p10–p90 regional.
- A comparação jan–set está identificada como fixa, independente das datas
  livres. Uma faixa de medianas estaduais não recebe o título de mediana regional.
- O CSV agora carrega cargo, área, intervalo selecionado e base monetária.
  Os valores exportados permanecem mensais, em agregado.
- A fonte contém cinco admissões com UF 99 (abr, mai e ago/2026), presentes no
  Brasil mas sem associação regional. O painel explica a diferença; não há
  atribuição artificial a algum estado para forçar a soma das regiões.

## Requisitos e limites

Foram relidos os critérios CC01–CC10 em
`../00_referencias/criterios_avd_cc.pdf`, com foco em clareza, fidelidade dos
dados, segmentações e validação funcional (CC06, CC08 e CC09). A revisão não
refez os notebooks nem os modelos: seus diagnósticos continuam disponíveis.

O pacote não contém microdados para recalcular percentis de qualquer combinação
nova de estados e meses. Os filtros das cinco regiões somam contagens de UFs
sem duplicar os agregados de Brasil/Nordeste. Distribuições disponíveis são
reutilizadas somente com correspondência exata de meses. Quando não existe
distribuição conjunta, o painel mostra variação de medianas, não uma estimativa
inventada da distribuição salarial. A regra mínima de 30 salários permanece.

Os testes foram atualizados para os controles `de`/`até` e o novo padrão Brasil.
Incluem as cinco regiões, reset, troca de área, datas invertidas, mês único,
intervalo arbitrário e preservação de percentis exatos. Validação técnica não
substitui avaliação estruturada com usuários.

## Validação e preparação para apresentação

- **37 testes automatizados aprovados** na revisão, abrangendo dados e interface.
- Verificação no navegador em 1440 × 1000 e 390 × 1000: cinco abas, filtros
  regionais, intervalo livre, reset, datas invertidas e conteúdo do CSV.
- Conferência visual do layout móvel, com filtros e valores sem sobreposição.
- Não foram encontrados arquivos temporários, logs ou microdados versionados.
  Caches e originais locais foram preservados, não apagados.
- O verificador de navegador atual é `verificar_filtros.py`. O verificador
  da ampliação anterior usa o controle antigo de período e é histórico.
- Não houve retreino nem troca do pacote de dados. O classificador de busca
  ativa continua com recall limitado e não deve ser usado individualmente.

Para demonstrar, comece em Brasil e nos 21 meses, selecione Nordeste e PE,
depois compare jan–set/2025 e jan–set/2026. Explique que uma faixa de medianas
mensais não é a distribuição salarial do período. Confirme o endereço publicado
antes da banca; mantenha também a versão local disponível.
