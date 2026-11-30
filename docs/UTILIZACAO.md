# Utilização do BeamsEC2

1. Guarde a tabela-tipo e importe os esforços em CSV ou XLSX. Cada linha corresponde a uma viga, posição e combinação. Confirme unidades e eixos locais.
2. Confirme geometria, comprimento, materiais e recobrimento antes do cálculo.
3. Classifique as combinações pelos campos ELU, ELS característica, frequente e quase-permanente. Aceitam-se listas e intervalos, como `101-117 201-208`. A classificação deve vir do modelo de análise; CQC não identifica o regime ELS. Casos não classificados ficam excluídos. Uma combinação não pode pertencer a dois grupos.
4. Para completar as verificações ELS implementadas, forneça combinações característica e quase-permanente. A característica governa tensões no aço e betão; a quase-permanente governa fendilhação e controlo da hipótese de fluência linear. Os resultados frequentes são informativos nesta implementação.
5. Defina condição de apoio, histórico de carregamento, idades, humidade e retração de acordo com o modelo. Confirme a armadura utilizada e a sua distribuição ao longo do vão.
6. Calcule e consulte os estados individuais, casos governantes e diagnóstico ELS. Exporte PDF para apresentação e XLSX para auditoria. A exportação mantém a janela ativa e usa uma cópia dos resultados e parâmetros do instante em que foi iniciada.

## Âmbito desta fase

O programa verifica tensões e fendilhação nas secções com esforços importados. `Station` não é utilizado. Não são inventadas coordenadas, interpolados esforços ou integradas flechas. A verificação de deformação está fora do âmbito: um OK das verificações de secção não significa que a flecha foi verificada. Os esforços importados devem representar as secções relevantes; não se demonstra, por esta análise pontual, que os extremos interiores omitidos cumprem.

Fluência e retração são calculadas automaticamente. Defina humidade RH, idade de carregamento, idade final e classe de cimento. A dimensão equivalente h0 é calculada como 2Ac/u; o início da secagem ts=7 dias é uma hipótese simplificada explicitamente registada. Estes dados influenciam os resultados e devem corresponder ao projeto.

Combinações ausentes e esforço normal relevante continuam a exigir revisão. Neste último caso, trata-se de uma limitação do modelo ELS de flexão simples: as combinações podem estar presentes e ainda assim ser necessária uma verificação N-M dedicada. Não se resolve esta limitação acrescentando Station.

## Memória XLSX

A distribuição apresenta 11 folhas com identificação, parâmetros, resumo, esforços importados, ELU por caso, ELS por armadura distinta, pormenorização, classificação das combinações, ELS por combinação, validação e notas. O identificador da armadura permite cruzar o resumo com a auditoria ELS sem repetir a mesma verificação por todos os casos ELU. O ficheiro de origem é identificado pelo nome, sem o caminho privado do computador.

## Eixos locais

O modelo considera X longitudinal e FX axial: a torção corresponde a MX. A flexão MY associa-se ao corte FZ; a flexão MZ associa-se ao corte FY. Confirme também a orientação da secção. A aplicação rejeita pares de eixos incompatíveis com este modelo; não transforma automaticamente esforços globais em locais.
