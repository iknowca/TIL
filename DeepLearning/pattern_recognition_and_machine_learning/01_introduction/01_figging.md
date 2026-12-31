## 1. 문제 설정
$\sin(2\pi x)$에 잡음을 섞은 데이터 N개를 만들고.
이 데이터에 M차 다항식을 피팅한다.
$$
y(x, \mathbf w) = w_0 + w_1 x + w_2 x^2 + \dots + w_Mx^M
$$
## 2. 오차 함수
예측값과 실제값 차이의 제곱합을 최소화한다.
$$
E(\mathbf w) = {1\over 2} \sum^N_1 {\{ y(x_n, \mathbf w)-t_n\}^2}
$$

설계 행렬 $\Phi$를 만들면 (각 행이  $[1, x, x^2, \cdots, x^M]$ ) 해는 다음과 같다.

$$
\mathbf w^* = 
\mathbf{(\Phi^T\Phi)^{-1}}\Phi^T t
$$
