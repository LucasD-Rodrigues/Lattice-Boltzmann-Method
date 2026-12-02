# Resultados das simulacoes

## Comparacao entre geometria central e geometria assimetrica

Os dois casos foram calculados em uma malha de `400 x 220` nós com
`tau = 0.8`, velocidade de entrada `u_in = 0.05 lu/ts`, `1.000` passos e
intervalo de registro de `100` passos.

O arquivo [`data/lattice-boltzmann.npz`](../data/lattice-boltzmann.npz) corresponde
a elipse central. O arquivo
[`data/lattice-boltzmann-asymmetric.npz`](../data/lattice-boltzmann-asymmetric.npz)
corresponde a elipse deslocada 20 unidades do SVG no sentido positivo de `y`.
Os campos finais do caso assimetrico apresentaram densidade entre
`0.9999999999999999` e `1.0390584578436717`, velocidade horizontal entre
`-0.01682391806221082` e `0.06168232357173209`, e velocidade vertical entre
`-0.024436060813450834` e `0.03208564176874486`.

### Campos finais assimetricos

![Campos finais assimetricos](../asymmetric-final-fields.png)

A figura mostra a densidade, a velocidade horizontal e a magnitude da velocidade
no passo final. Os eixos representam as coordenadas `x` e `y` do dominio em
unidades do SVG; a cor representa a grandeza indicada em cada painel.

### Diferenca da velocidade horizontal

![Comparacao da velocidade horizontal](../asymmetric-vx-comparison.png)

A primeira coluna mostra `u_x` na geometria central, a segunda mostra `u_x`
no caso assimetrico e a terceira mostra a diferenca entre os dois campos.

### Evolucao temporal assimetrica

![Evolucao temporal assimetrica](../asymmetric-history.png)

Os paineis mostram a densidade e a componente horizontal da velocidade nos
instantaneos registrados de 0 a 1000 passos.

### RMS temporal assimetrico

![RMS do caso assimetrico](../asymmetric-rms.png)

As curvas apresentam o RMS da densidade e das componentes da velocidade
durante os instantaneos registrados.

## Sensibilidade a viscosidade: `tau = 0.7`

Foram executadas duas simulacoes controladas na geometria central, ambas com
malha `400 x 220`, velocidade de entrada `0.05 lu/ts`, `1.000` passos e
instantaneos a cada `100` passos. A unica diferenca entre os casos e
`tau = 0.8` e `tau = 0.7`; os dados foram salvos em
[`data/lattice-boltzmann-tau-0.8-comparison.npz`](../data/lattice-boltzmann-tau-0.8-comparison.npz)
e [`data/lattice-boltzmann-tau-0.7.npz`](../data/lattice-boltzmann-tau-0.7.npz),
sem substituir os arquivos preexistentes.

### Comparacao do campo de vorticidade

![Comparacao de vorticidade entre tau 0.8 e tau 0.7](../tau-0.7-vorticity-comparison.png)

Os paineis mostram a vorticidade bidimensional
`omega_z = d(u_y)/dx - d(u_x)/dy` no passo 1000 para `tau = 0.8` e `tau = 0.7`,
e a diferenca entre os campos. As velocidades foram diferenciadas na malha em
unidades de rede, portanto a vorticidade esta em `ts^-1`; os eixos espaciais
mostram coordenadas do SVG. Os dois primeiros paineis usam a mesma escala de
cores, permitindo comparar a distribuicao espacial. A vorticidade fica
concentrada nas proximidades do obstaculo. Com `D/u_in ≈ 1.680` passos de
tempo convectivo caracteristico, os 1.000 passos simulados ainda nao cobrem
um tempo convectivo completo; portanto, esta figura nao permite afirmar a
formacao de uma esteira desenvolvida, turbulencia plenamente desenvolvida ou
convergencia temporal.

O RMS da vorticidade nos nos fluidos foi `0.00119275 ts^-1` para `tau = 0.8`
e `0.00129794 ts^-1` para `tau = 0.7`; o RMS da diferenca entre campos foi
`0.00019900 ts^-1`. A viscosidade cinemática em unidades de rede diminui de
`0.1000` para `0.0667 lu²/ts`. Usando o diametro aproximado do obstaculo
(`84 lu`) como comprimento caracteristico, os numeros de Reynolds de entrada
estimados sao, respectivamente, `42` e `63`. Os resultados sao uma comparacao
de sensibilidade em apenas 1.000 passos, nao uma caracterizacao definitiva de
transicao ou turbulencia.

## Vorticidade no teste `tau = 0.55`

O arquivo [`data/lattice-boltzmann-turbulence-test.npz`](../data/lattice-boltzmann-turbulence-test.npz)
registra o caso com `tau = 0.55`, malha `400 x 220`, velocidade de entrada
`0.05 lu/ts`, `5.000` passos e intervalo de registro de `100` passos. Para o
diametro aproximado do obstaculo de `84 lu`, o Reynolds estimado e `Re ≈ 252`.

![Campo de vorticidade para tau 0.55 no passo 5000](../turbulence-test-vorticity.png)

A figura mostra somente a vorticidade
`omega_z = d(u_y)/dx - d(u_x)/dy` no passo 5.000. O campo foi calculado por
diferencas na malha, com unidade `ts^-1`; os eixos mostram coordenadas do SVG.
Nos nos fluidos, o intervalo observado foi de `-0.02955068` a `0.02683757 ts^-1`
e o RMS foi `0.00209810 ts^-1`. Este resultado de uma simulacao 2D e uma
visualizacao de rotacao do escoamento; nao comprova turbulencia tridimensional
plenamente desenvolvida nem convergencia estatistica.

O notebook [`turbulence-vorticity.ipynb`](../turbulence-vorticity.ipynb)
carrega o arquivo `.npz` existente e reproduz o mapa de vorticidade.

### Componente horizontal da velocidade e linhas de corrente

![Componente horizontal da velocidade com linhas de corrente](../turbulence-test-ux-streamplot.png)

Esta figura separada mostra `u_x` em cor (`lu/ts`) e sobrepoe as linhas de
corrente do campo de velocidade `(u_x, u_y)`. As linhas sao interrompidas nas
regioes solidas; os eixos espaciais estao em unidades do SVG. O mesmo notebook
reproduz esta figura.