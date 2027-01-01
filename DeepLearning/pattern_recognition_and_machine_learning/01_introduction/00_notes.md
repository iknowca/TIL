## 1.1 예시 다항식 곡선 피팅


목표는 훈련 집합들을 이용해서 어떤 새로운 입력값 $\hat x$가 주어졌을 때 타깃 변수 $\hat t$를 예측하는 것이다.

관측된 값들은 노이즈로 인해 변질되어 있어 각각 주어진 $\hat x$에 대해 어떤 값이 적합한 $\hat t$인지 불확실하다.

곡선을 피팅하는 데 있어 다음 형태의 다항식을 사용한다.

$$
y(x, \mathbf w) = w_0 + w_1x + w_2x^2 + \cdots + w_Mx^M = \sum^M_{j=0}w_jx^j
$$

다항 함수 $y(x, \mathbf w)$ 는 $x$에 대해서는 비선형이지만, 계수 $\mathbf w$에 대해서는 선형이다.

가장 널리 쓰이는 간단한 오차함수는 다음과 같이 ㅈ어진다.

$$
E(\mathbf w) = {1\over 2} \sum^N_{n=1}{\{y(x_n, \mathbf w)-t_n\}^2}
$$

$E(\mathbf w)$를 최소화 하는 $\mathbf w$값을 선택함으로써 이 곡선 피팅 문제를 해결할 수 있다.

오차함수는 이차 다항식의 형태를 지니고 있으므로 계수에 대해 미분하면 $\mathbf w$에 대해 선형인 식이 나올것이다.
이 오차함수를 최소화 하는 $\mathbf w$는 유일한 값인 $\mathbf w^*$를 찾아낼 수 있다.
결과에 해당하는 다항식은 함수 $y(x, \mathbf w^*)$형태를 띄게 된다.

잔차는 평균 제곱근 오차(RMS error)를 사용하는 것이 편리한 경우가 많다.
다음과 같이 정의된다.

$$
E_{RMS} = \sqrt{2E(\mathbf w^*)/N}
$$

최소 제곡법은 최대 가능도 방법의 특별항 사례이다.

#### 정규화

페널티항 추가

$$
\tilde E(\mathbf w) = {1\over 2} \sum_{n=1}^N(y(x_n, \mathbf w) - t_n)^2 + {\lambda\over 2} \|\mathbf w\|^2
$$

통계학에서는 수축법이라고 부르는 경향이 있으며
딥러닝 관점에서는 redge regression, weight decay라고 부른다.

## 1.2 확률론

$X=x_i, Y=y_j$ 인 경우 $n_{ij}$ 라고할때,
$P(X=x_i) = c_i, P(Y=y_j) = r_j$

#### sum rule

이때 결합확률

$$
P(X=x_i, Y=y_j) = {n_{ij}\over N}이 된다.
$$

이때, $P(X=x_i) = c_i/N$ 이며,
곧, $\sum^L_{j=1} P(X=x_i, Y=y_j)$ 가 된다

이때, $P(X=x_i)$ 를 marginal probability라고 한다.

$P(Y=y_j|X=x_i)$ 를 conditional probability라고 한다.

#### product rule

$$
\begin{align}
P(X=x_i, Y=y_j) &= {n_{ij}\over N} = {n_{ij}\over c_i}{c_i\over N}\\
&=P(Y=y_j|X=x_i)P(X=x_i)
\end{align}
$$

#### Bayes' theorem

$$
\begin{align}
P(X, Y) &= P(Y, X) \\
P(Y|X)P(X) &= P(X|Y)P(Y) \\
P(Y|X) &={P(X|Y)P(Y)\over P(X)}
\end{align}
$$

#### independent

$P(X, Y) = P(X)P(Y)$ 인 경우 independent라고 표현하며, $P(Y|X) = P(Y)$.

### 1.2.1 확률 밀도

$x$ 가 $(x, x+\delta x)$ 구간 안의 값을 갖고 확률이 $p(x)\delta x$ 로 주어진다면, $p(x)$ 를 $x$ 의 probability density라고 한다.

$x$ 가 $(a, b)$ 구간 사이의 값을 가질 확률은 다음과 같다.

$$
\begin{align}
P(x \in (a, b)) &= \int^b_ap(x) dx \\
p(x) &\ge 0 \\
\int^\infty_{-\infty} p(x) dx &= 1
\end{align}
$$

확률 분포 함수는 야코비안 인자로 인해, 비선형 변수 변환시에 단순 함수와는 다른 방식으로 변한다.

$$
\begin{align}
x &= g(y) \\
\tilde f(y) &=f(g(y))
\end{align}
$$

$P_x(x)$ 와 $P_y(y)$ 는 서로 다른 확률 밀도를 갖는다.

$$
\begin{align}
(x, \delta x) &\rightarrow (y, \delta y) \\
P_x(x)\delta x &\simeq P_y(y)\delta y \\
P_y(y) &= P_x(x)\left|{dx\over dy}\right| \\
&=P_x(g(y))|g'(y)|
\end{align}
$$

#### cummulative distribution function

$x$ 가 $(-\infty, z)$ 범위에 속할 확률

$$
P(z) = \int^z_\infty p(x) dx
$$

$P'(x) = p(x)$

#### sum rule

$$
P(x) = \int p(x, y) dy
$$

#### product rule

$$
P(x, y) = p(y|x) p(x)
$$

### 1.2.2 기댓값과 공분산

$p(x)$ 하에 $f(x)$의 평균을 expectation $\mathbb E[f]$ 라고 한다.

#### 이산 분포

$$
\mathbb E[f] = \sum_x p(x)f(x) dx
$$

#### 연속 분포

$$
\mathbb E[f] = \int p(x)f(x) dx
$$

유한한 N개의 포인트 유한한 합산의 경우

$$
\mathbb E[f] \simeq {1\over N}\sum_1^Nf(x_n)
$$

#### conditional expectation

$$
\mathbb E_x[f|y] = \sum_x p(x|y) f(x)
$$

#### $f(x)$의 variance

$$
\begin{align}
\text{var}[f] &= \mathbb E [f(x) - \mathbb E[f(x)]^2] \\
&=\mathbb E[f(x)^2] - \mathbb E[f(x)]^2
\end{align}
$$

#### 두 확률 변수 $x, y$에 대한 covariance

$$
\begin{align}
\text{cov}[x, y] &= \mathbb E_{xy}[(\mathbf x - \mathbb E[\mathbf x])(\mathbf y - \mathbb E[\mathbf y])] \\
&= \mathbb E_{xy}[\mathbf{xy}^T]-\mathbb E[\mathbf x]\mathbb E[\mathbf y] 
\end{align}
$$

벡터 $\mathbb x$의 구성 원소간의 공분산을 고려하는 경우

$$
\text{cov}[\mathbf x] \equiv \text{cov}[\mathbf x, \mathbf  x]
$$

### 1.2.3 베이지안 확률

베이지안 정리는 관측값들을 이용하여 사전 확률을 사후 확률로 바꾼다.

데이터를 관측하기 전의 $\mathbf w$에 대한 우리의 가정을 사전 확률 분포 $p(\mathbf w)$로 표현한다.

관측된 데이터 $\mathcal D=\{t_1, t_2, ..., t_n\}$을 조건부 확률 $p(\mathcal D|\mathbf w)$ 로써 작용한다.

이 경우, 베이지안 정리는 다음의 형태를 띈다.

$$
p(\mathbf w|\mathcal D) = {p(\mathcal D|\mathbf w)p(\mathbf w)\over p(\mathcal D)}
$$

사후 확률 $p(\mathbf w|\mathcal D)$는 $\mathcal D$를 관측한 후의 $\mathbf w$의 불확실성이다.

$p(\mathcal D|\mathbf w)$는 $\mathcal D$를 바탕으로 계산된다.

이 값은 $\mathbf w$의 함수로 볼 수 있으며, likelihood function 가능도 함수라고 한다. $\mathbf w$에 대해 관측된 $\mathcal D$가 얼마나 그렇게 나타날 가능성이 있는지 포현한다.

$p(\mathcal D|\mathbf w)$는 확률 분포가 아니며 $\mathbf w$에 대해 적분해도 1이 될 필요가 없다.

가능도 함수에 대한 정의를 바탕으로 베이지안 정리를 다음처럼 나타낼 수 있다.

$$
\text{Posterior} \propto \text{Likelihood} \times \text{Prior}
$$

$p(\mathcal D)$ 는 $p(\mathbf w|\mathcal D)$ 가 확률 분포가 되시위해 적분값을 1로 만들어주기 위한 정규화 상수

양변을 $\mathbf w$에 대해 적분하면, $p(\mathcal D)$를 사전확률과 가능도 함수로 표현할 수 있다.

$$
p(\mathcal D) = \int p(\mathcal D|\mathbf w)p(\mathbf w)d\mathbf w
$$

가능도 함수 $p(\mathcal D|\mathbf w)$는 베이지안 확률 관점과 빈도적 확률 관점에서 각각 중요한 역할을 차지한다.

### 1.2.4 가우시안 분포

Gaussian distribution, normal distribution

$$
\mathcal N(x|\mu, \sigma) = {1\over\sqrt{2\pi \sigma^2}}\exp{\left(-{(x-\mu)^2\over 2\sigma^2}\right)}
$$
* $\mu$: mean
* $\sigma^2$: variance
* $\sigma$: standard deviation
* $\beta$ = ${1\over \sigma^2}$: precision 

$$
\mathcal N(x|\mu, \sigma) > 0
$$
$$
\int^\infty_{-\infty}\mathcal N(x|\mu, \sigma) dx = 1
$$
$$
\mathbb E[x] = \int^\infty_{-\infty} \mathcal N(x|\mu, \sigma) x dx = \mu
$$
$$
\mathbb E[x^2] = \int^\infty_{-\infty} \mathcal N(x|\mu, \sigma) x^2 dx = \sigma^2 + \mu^2
$$
$$
\text{var}[x] = \mathbb E[x^2] - \mathbb E[x]^2 = \mu
$$

연속 변수로 이루어진 $D$차원 벡터 $\mathbf x$에 대한 가우시안 분포
$$
\mathcal N(\mathbf x|\boldsymbol{\mu}, \boldsymbol \Sigma^2) = {1\over (2\pi)^{D/2}}\exp\left(-{1\over2} (\mathbf x - \boldsymbol \mu)^T\boldsymbol\Sigma^{-1}(\mathbf x - \boldsymbol \mu)\right)
$$
* $\boldsymbol\mu$: $D$차원 평균값
* $\boldsymbol\Sigma$: $D\times D$차원 공분산
* $|\boldsymbol\Sigma|$: $\boldsymbol\Sigma$의 행렬식

같은 분포에서 독립적으로 추출된 데이터 포인터 들을 independent and identically distributed. i.i.d 라고 한다.
두 독립 사건의 결합 확률은 각 사건의 주변 확률의 곱이므로, $\mathbf x$는 i.i.d이고, $\mu, \sigma^2$이 주어졌을때, 조건부 확률은 다음과 같다.
$$
p(\mathbf x|\mu, \sigma^2) = \prod^N_{n=1}\mathcal N(x_n|\mu, \sigma^2)
$$
$\mu, \sigma^2$의 함수로 보면 위 식은 가우시안 분포의 가능도 함수에 해당한다.

로그 가능도 함수는 다음과 같이 나타난다.
$$
\ln p(\mathbf x|\mu, \sigma^2) = -{1\over 2\sigma^2} \sum^N_{n=1}(x_n-\mu)^2 - {N\over2}\ln \sigma^2 - {N\over 2}\ln(2\pi)
$$

$\mu$에 대해 최대 가능도 해는 다음과 같다
$$
\mu_{\text{ML}} = {1\over N}\sum^N_{n=1}x_n
$$
이는 관찰된 값 $\{x_n\}$의 평균인 표본 평균이다.

$\sigma^2$에 대해 최대 가능도 해는 다음과 같다.
$$
\sigma^2_{\text{ML}} = {1\over N}\sum^N_{n=1}(x_n-\mu_{\text{ML}})^2
$$
이는 표본 평균에 대해 계산된 표본 분산이다.

$$
\mathbb E[\mu_{\text{ML}}] = \mu 
$$
$$
\mathbb E[\sigma^2_{\text{ML}}] = \left({N-1\over N}\right)\sigma^2
$$

최대 가능도 추정으로 평균은 올바르게 구할 수 있지만, 분산은 $(N-1)/N$안큼 과소 평가하게 된다.

불편 표본 분산
$$
\tilde \sigma ^2 = {N-1 \over N}\sigma^2_{\text{ML}} = {1\over N-1}\sum^N_{n=1}(x_n-\mu_{\text{ML}})^2 
$$
