# Problema: escoamento bidimensional com obstáculos

## Enunciado

Desenvolver um programa para simular o escoamento bidimensional de um fluido pelo método de Lattice-Boltzmann, usando uma rede hexagonal. A geometria do domínio e as condições de entrada e saída do escoamento devem ser definidas pelo usuário em uma imagem vetorial no formato SVG.

No SVG, o domínio representa a região de cálculo. Uma região retangular vermelha posicionada em um dos lados do domínio indica a entrada do fluido; uma região retangular azul em um dos lados indica a saída. Formas pretas dentro do domínio representam obstáculos sólidos. A área restante é a região fluida. As cores devem ser usadas de forma consistente para que o programa possa identificar essas regiões.

O programa deve interpretar a geometria descrita no SVG, simular o escoamento e apresentar os campos resultantes sobre o domínio. Entre as visualizações esperadas estão a distribuição de densidade do fluido e o campo de velocidades, que pode ser representado por linhas de corrente (`streamplot`).

## Requisitos da entrada

- Receber um arquivo SVG que descreva o domínio bidimensional.
- Identificar a região de entrada em vermelho e a região de saída em azul, ambas associadas às bordas do domínio.
- Identificar como obstáculos as formas pretas contidas no domínio.
- Tratar a parte não marcada como fluido.

## Sugestões de parâmetros numéricos

Os valores abaixo são um ponto de partida para testes de escoamento laminar em unidades de rede. Não são resultados validados nem limites obrigatórios; devem ser ajustados após a escolha e a verificação do modelo de rede e do esquema de colisão.

| Parâmetro | Sugestão inicial | Observação |
|---|---:|---|
| Dimensão do domínio | 400 × 100 nós | Domínio retangular com razão de aspecto 4:1. |
| Espaçamento entre nós vizinhos | 1 unidade de rede (lu) | Para uma rede hexagonal, usar a geometria da rede ao mapear as coordenadas do SVG; linhas adjacentes podem ser deslocadas. |
| Passo de tempo | 1 unidade de tempo de rede (ts) | Usar unidades de rede durante a simulação. |
| Densidade inicial de referência | 1 | Valor adimensional em unidades de rede. |
| Velocidade na entrada | 0,05 lu/ts | Velocidade baixa inicial; ajustar de acordo com o regime e a estabilidade numérica. |
| Parâmetro de relaxação BGK, `tau` | 0,8 | Aplicável somente se for adotado o esquema BGK; deve respeitar as restrições de estabilidade do modelo. |
| Número de passos | 20.000 | Sugestão para uma primeira execução; verificar se o escoamento atingiu o estado desejado. |
| Intervalo de gravação | 100 passos | Salvar um campo a cada 100 passos para visualização. |

Como exemplo de convenção para uma rede D2Q7 padrão com `c_s² = 1/4` e colisão BGK, a viscosidade cinemática em unidades de rede é `nu = c_s² (tau - 1/2)`. Com `tau = 0,8`, isso corresponde a `nu = 0,075 lu²/ts`. Se a implementação usar outro modelo ou outra normalização, recalcular a relação em vez de reutilizar esse valor.

No SVG, usar `viewBox` para definir as coordenadas do desenho e mapear seus limites para a dimensão escolhida da rede. Se forem necessárias dimensões em unidades físicas, informar também a escala física por unidade de rede; não misturar valores físicos com unidades de rede sem essa conversão.

## Resultados esperados

- Simular o transporte do fluido no domínio definido pelo SVG, considerando a entrada, a saída e os obstáculos.
- Exibir a distribuição de densidade e o campo de velocidades no domínio simulado.
