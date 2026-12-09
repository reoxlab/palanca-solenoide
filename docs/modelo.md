# Modelo de la palanca con solenoide

Se usan tres coordenadas horizontales independientes, $r=(x,x_1,x_2)$, y una carga $q$ con corriente $I=\dot q$. La coordenada vertical $y_i=\sqrt{\ell_i^2-(x_i-x)^2}$ es la distancia al centro de la palanca. Los subíndices 1 y 2 indican los conjuntos superior e inferior. Se emplea la rama positiva de la raíz y la configuración integrada satisface $|x_i-x|<\ell_i$.

Se define $J_{ij}=\partial y_i/\partial r_j$ y se resuelve $A(r)\ddot r=F$, donde $A=\operatorname{diag}(M,m_1,m_2)+J^T\operatorname{diag}(m_r+m_i)J$. La fuerza $F$ suma los gradientes elásticos, la contribución geométrica $-J^T\operatorname{diag}(m_r+m_i)h$, el acoplamiento $\Phi'(x)I$ y el tope. El vector $h$ tiene componentes $h_i=-\ell_i^2(\dot x_i-\dot x)^2/y_i^3$, obtenidas al derivar dos veces las restricciones.

El circuito satisface $L\dot I+RI+q/C+\Phi'(x)\dot x=V_s(t)$, donde $L$ es la inductancia, $R$ la resistencia, $C$ la capacitancia y $V_s$ la tensión aplicada. El flujo se modela con $\Phi(x)=\Phi_0[1+\tanh((x+d-x_c)/w)]/2$, donde $\Phi_0$ es el flujo enlazado de saturación, $d$ la compensación de posición, $x_c$ el centro nominal y $w$ el ancho de transición.

## Parámetros y estado inicial

| Símbolo | Valor | Criterio |
| --- | ---: | --- |
| $M$ | 0,42 kg | Masa efectiva del conjunto central con el imán. |
| $m_1,m_2$ | 0,24 y 0,30 kg | Masas móviles de sobremesa con una asimetría moderada. |
| $m_r$ | 0,11 kg por riel | Aporte inercial de cada riel vertical. |
| $\ell_1,\ell_2$ | 0,22 y 0,24 m | Brazos de escala decimétrica con espacio para el desplazamiento lateral. |
| $k_1,k_2,k_3,k_4$ | 18, 22, 24 y 20 N/m | Muelles horizontales blandos, con rigideces por pareja de 40 y 44 N/m. |
| $K_1,K_2$ | 36 y 44 N/m | Rigideces verticales del mismo orden que cada pareja horizontal. |
| $a$ | 0 m | Origen de la posición de equilibrio horizontal de ambas masas. |
| $Y$ | 0,250 m | Distancia vertical de referencia por encima de ambas longitudes. La precarga vertical favorece el retorno hacia el centro. |
| $L$ | 0,24 H | Inductancia efectiva de una bobina, constante durante la carrera. |
| $C$ | 470 µF | Capacitancia dentro del intervalo de diseño que da transitorios eléctricos resolubles. |
| $R$ | 12 Ω | Resistencia serie efectiva que amortigua los transitorios de corriente. |
| $\Phi_0$ | 0,18 Wb | Flujo enlazado efectivo en la bobina. Con el ancho elegido se obtiene una pendiente central de 6 Wb/m, equivalente a 6 N/A. |
| $d$ | 0 m | Se absorbe la compensación en el origen elegido. Centro de máxima pendiente en $x=x_c$. |
| $x_c$ | 0,008 m | Centro de la transición desplazado ligeramente hacia la bobina. |
| $w$ | 0,015 m | Transición del flujo enlazado a escala centimétrica. |
| $V_s$ | ±8 V | Onda cuadrada bipolar que empieza en +8 V y alterna cada 0,60 s. |
| $T_b$ | 1,20 s | Tiempo entre dos flancos ascendentes. |
| $x_b$ | 0,052 m | Umbral de contacto que se alcanza en el extremo positivo de la carrera. |
| $k_b$ | 65 N/m | Rigidez de contacto superior a la de cada pareja horizontal. |
| $c_b$ | 0,80 N·s/m | Amortiguamiento viscoso aplicado durante el contacto. |

Se inicia con $r=(-0{,}078, 0{,}012, -0{,}009)$ m, $\dot r=(0{,}19, 0, 0)$ m/s y $q=I=0$. Se integra durante 15 s mediante DOP853, con tolerancias relativa y absoluta de $2\times10^{-10}$ y $2\times10^{-12}$, respectivamente, y paso máximo de 3 ms. Cada cambio de polaridad inicia un tramo con el estado final del anterior.

## Balance y mediciones

Se incluye $k_b(x-x_b)_+^2/2$ en $U_k$, donde $(x-x_b)_+=\max(0,x-x_b)$. Así, la potencia $P_b=c_b\dot x^2\mathbf{1}_{x>x_b}$ corresponde a la disipación del tope, y la energía elástica del contacto se contabiliza como almacenamiento. El intercambio entre subsistemas se cancela en el balance mediante los términos $+\Phi'I\dot x$ y $-\Phi'I\dot x$.

Se integra el trabajo neto $W(t)=\int_0^t(V_sI-RI^2-P_b)\,dt$ como variable auxiliar. El residuo indicado es el máximo de $|E(t)-E(0)-W(t)|$ sobre los nodos del integrador y sus puntos medios. En las pruebas se calculan también $\dot I$ y $\dot E$ mediante diferencias centradas en el interior de cada tramo, con separación de 2 µs a cada lado. Se refinan los picos de la tabla con la interpolación densa de DOP853.

Se obtiene un residuo máximo de 6,92 × 10⁻⁸ V en el circuito y de 8,94 × 10⁻⁸ W en el balance diferencial, con 241 muestras por tramo en ambas mediciones.

| Magnitud | Valor | Instante |
| --- | ---: | ---: |
| Máximo de valor absoluto de x | 8,094 cm | 1,100880 s |
| Máximo de valor absoluto de I | 495,440 mA | 4,814145 s |
| Energía final | 55,771 mJ | 15,000000 s |
| Residuo máximo acumulado | 5,7503 × 10⁻¹² J | Muestreo de toda la integración |

La carrera va aproximadamente de −8,094 a +7,005 cm. La gráfica usa el tiempo simulado, de 0 a 15 s. El dibujo proyecta los recorridos verticales para dejar espacio a las conexiones y mantiene la misma escala horizontal para los puntos móviles.

En la versión v1.1.0 el núcleo numérico de [`palanca.py`](../palanca.py) y todas las mediciones anteriores permanecen sin cambios; los detalles de la verificación audiovisual se recogen en [verificacion.md](verificacion.md).
