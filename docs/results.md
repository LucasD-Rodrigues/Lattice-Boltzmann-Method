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