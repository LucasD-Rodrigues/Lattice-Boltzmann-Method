# Modelo físico e método numérico

## Geometria carregada do SVG

O programa utiliza o arquivo SVG como especificação bidimensional do domínio ((Eq. 1)).
As regiões são interpretadas pelas cores definidas no enunciado:

- retângulo vermelho: entrada do fluido;
- retângulo azul: saída do fluido;
- formas pretas: obstáculos sólidos;
- região não marcada: fluido.

O domínio do escoamento é limitado pelo maior retângulo branco do SVG. Suas coordenadas são transferidas para uma malha cartesiana D2Q9 de `Nx × Ny` nós. Cada nó recebe o estado de fluido, obstáculo, entrada ou saída. Para os resultados iniciais deste projeto foram adotados `Nx = 400`, `Ny = 220`, correspondentes a uma resolução lateral maior que a largura física relativa do domínio enviado.

Uma segunda geometria está disponível em
[`docs/lattice-boltzmann2.svg`](lattice-boltzmann2.svg). Nesta configuração,
a elipse preta foi deslocada 20 unidades do SVG no sentido positivo do eixo
vertical. Esse deslocamento rompe a simetria superior-inferior do domínio e
permite comparar o escoamento assimétrico com a geometria original.

## Modelo Lattice-Boltzmann D2Q9

Os nove vetores de velocidade da rede D2Q9 são ((Eq. 2)):

$$
\mathbf c_i \in
\{(0,0),(1,0),(0,1),(-1,0),(0,-1),
(1,1),(-1,1),(-1,-1),(1,-1)\},
$$

com pesos ((Eq. 3)):

$$
w_0=\frac{4}{9},\qquad
w_{1,\ldots,4}=\frac{1}{9},\qquad
w_{5,\ldots,8}=\frac{1}{36}.
$$

Cada nó possui nove funções de distribuição `f_i`. A densidade e a velocidade macroscópica são obtidas por ((Eq. 4)):

$$
\rho=\sum_i f_i,\qquad
\mathbf u=\frac{1}{\rho}\sum_i f_i\mathbf c_i.
$$

### Distribuição de equilíbrio

A distribuição de equilíbrio empregada pelo modelo BGK é ((Eq. 5)):

$$
f_i^{eq}=w_i\rho\left(
1+3\mathbf c_i\cdot\mathbf u
+\frac{9}{2}(\mathbf c_i\cdot\mathbf u)^2
-\frac{3}{2}\mathbf u\cdot\mathbf u
\right).
$$

### Colisão e propagação

As etapas implementadas são colisão BGK ((Eq. 6)):

$$
f_i^*(\mathbf x,t)
=f_i(\mathbf x,t)
-\frac{f_i(\mathbf x,t)-f_i^{eq}(\mathbf x,t)}{\tau},
$$

seguida da propagação ((Eq. 7)):

$$
f_i(\mathbf x+\mathbf c_i,t+1)=f_i^*(\mathbf x,t).
$$

A viscosidade cinemática em unidades de rede é ((Eq. 8)):

$$
\nu=c_s^2(\tau-\tfrac{1}{2}),
\qquad c_s^2=\frac{1}{3}.
$$

Foram adotados inicialmente `tau = 0.8`, `rho = 1` e `u_in = 0.05 lu/ts`. Assim, `nu = 0.1 lu²/ts`. Essas escolhas têm baixa compressibilidade numérica e estabilidade inicial.

Na comparacao de sensibilidade documentada em
[`docs/results.md`](results.md), tambem foi executado o caso `tau = 0.7`.
Pela (Eq. 8), isso corresponde a `nu = 0.0667 lu²/ts`, menor que a viscosidade
do caso de referencia. Para a velocidade de entrada `u_in = 0.05 lu/ts` e o
diametro aproximado do obstaculo de `84 lu`, o numero de Reynolds estimado e
`Re ≈ 63`; essa estimativa caracteriza o parametro de entrada, nao valida por
si so um regime turbulento.

Um teste adicional com `tau = 0.55` tem `nu = 0.0167 lu²/ts` e, para as mesmas
`u_in` e dimensao do obstaculo, `Re ≈ 252`. O campo e bidimensional; seus
resultados indicam a resposta deste modelo 2D e nao demonstram turbulencia
tridimensional.

## Condições de contorno

Nos nós sólidos e nas superfícies superior e inferior, a implementação utiliza aproximação de parede sem deslizamento por bounce-back completo ((Eq. 9)):

$$
f_i(\mathbf x,t+1)=f_i^{*}_{\bar i}(\mathbf x,t),
$$

onde `bar i` identifica a direção oposta a `i`.

Na entrada, aplica-se densidade unitária e velocidade uniforme horizontal `u_in` pela distribuição de equilíbrio ((Eq. 10)). Na saída, usa-se extrapolação de densidade e velocidade da penúltima coluna ((Eq. 11)).

## Execução inicial verificável

O script principal [`calculations.py`](../calculations.py) realiza a leitura do SVG, monta a malha D2Q9, executa a simulação e salva os campos em [`data/lattice-boltzmann.npz`](../data/lattice-boltzmann.npz). O arquivo mantém os campos finais e históricos de densidade e componentes da velocidade, além das máscaras de entrada, saída, obstáculo e fluido.

Para a primeira execução técnica foram usados os parâmetros `Nx = 400`, `Ny = 220`, `tau = 0.8`, `u_in = 0.05`, `1.000` passos e um intervalo de gravação de `100` passos. O teste foi concluído com densidade finita, velocidades finitas e um número positivo de nós marcados em cada máscara. Os intervalos observados no estado final foram:

- densidade: de `0.9999999999999999` a `1.035290872273767`;
- velocidade horizontal: de `-0.006578673143848691` a `0.05962993883067024`;
- velocidade vertical: de `-0.024687879060224214` a `0.024825764340439305`.

Os limites apresentados são fatos desta execução curta e não representam convergência ao estado estacionário. Uma execução adicional está planejada com `10.000` passos para avaliar o regime observado pelo projeto.