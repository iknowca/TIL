# Chapter 2. 프로그래밍 기본

## 핵심 요약

- **스레드 생성과 종료 대기** — C는 `pthread_create()`와 `pthread_join()`, Rust는 `thread::spawn()`과 `JoinHandle::join()`을 사용한다.
- **공유 데이터의 동기화** — C의 `volatile`은 접근 최적화에 관한 한정자다. 스레드 간 공유 데이터를 다룰 때는 원자 연산이나 뮤텍스 등으로 동기화한다.
- **값과 참조의 수명** — C에서는 스레드에 전달한 포인터의 대상이 마지막 접근까지 살아 있어야 한다. Rust에서는 소유권, 차용, 라이프타임 규칙으로 값과 참조의 사용 범위를 검사한다.
- **Rust의 트레이트와 실패 처리** — 트레이트 제약은 제네릭 타입에 필요한 연산을 명시한다. `?`는 실패를 호출자에게 전파하고, `unwrap()`은 실패하면 패닉을 일으킨다.

## 2.2 C

### 2.2.1 POSIX 스레드

`pthread_create()`는 시작 함수와 인자를 받아 새 스레드를 만든다. 생성 호출이 성공하면 호출자는 `pthread_t` 식별자를 받는다. 새 스레드와 호출자 중 어느 쪽이 먼저 실행될지는 보장되지 않는다.

- [pthread 예제](../src/chapter2/01_pthread/pthread.c)는 스레드 열 개를 만든 뒤 `pthread_join()`으로 각각의 종료를 기다리고 반환값을 받는다. 생성 순서대로 join하더라도 작업 스레드의 출력 순서는 달라질 수 있다.
- [Detached thread 예제](../src/chapter2/02_detached_thread/detached_thread.c)는 `PTHREAD_CREATE_DETACHED` 속성을 사용한다. detached 스레드의 자원은 스레드가 종료될 때 자동으로 회수되며 `pthread_join()`으로 기다릴 수 없다.

<!-- detached 예제의 `sleep(7)`은 시연을 위한 대기 시간이며 작업 완료를 보장하지 않는다. 종료를 직접 기다려야 하면 joinable 스레드와 `pthread_join()`을 사용한다. detached 스레드의 완료를 별도로 알려야 하면 조건 변수 같은 동기화 수단을 사용한다. -->

작업의 완료를 기다려야 하면 joinable 스레드에 `pthread_join()`을 호출한다. Detached 예제의 `sleep(7)`은 호출 스레드를 잠시 멈추는 시연용 코드다. [pthread_create(3)](https://man7.org/linux/man-pages/man3/pthread_create.3.html), [pthread_detach(3)](https://man7.org/linux/man-pages/man3/pthread_detach.3.html)

<!-- 예제의 pthread 함수는 실패 시 오류 번호를 반환하므로, `perror()`로 `errno`를 읽기보다 반환값을 저장해 `strerror(rc)`로 출력한다. join 결과 역시 `char **`를 `void **`로 캐스팅하는 대신 `void *result`를 선언하고 `&result`를 전달한다. -->

### 2.2.2 volatile

`volatile` 한정자를 이용하면 컴파일러가 해당 접근을 일반 메모리 접근과 같은 방식으로 생략하거나 합치지 않도록 할 수 있다.

#### 일반 접근과 volatile 접근 비교

```c
void wait_while_0(int *p) {
    while (*p == 0) {
    }
}
```

위 코드를 `-O3 -S` 옵션으로 컴파일한 AArch64 출력 예시는 다음과 같다. 구체적인 명령어와 레이블은 컴파일러와 버전, 대상 플랫폼에 따라 달라질 수 있다.
```asm
wait_while_0:
    ldr w8, [x0];
    cbz w8, .LBB0_2;
    ret
.LBB0_2:
b .LBB0_2;
```

첫 번째 예시에서는 `ldr`로 `*p`를 한 번 읽는다. 값이 0이면 다시 읽지 않고 `.LBB0_2`에서 같은 위치로 계속 분기한다.

`volatile` 한정자를 붙인 다음 예시에서는 매번 `*p`를 읽는다. `volatile int *p`에서 한정되는 것은 포인터 변수 `p`가 가리키는 `int`다.

```c
void wait_while_0(volatile int *p) {
    while (*p == 0) {
    }
}
```

```asm
_wait_while_0:                          ; @wait_while_0
	.cfi_startproc
; %bb.0:
LBB0_1:                                 ; =>This Inner Loop Header: Depth=1
	ldr	w8, [x0]
	cbz	w8, LBB0_1
; %bb.2:
	ret
	.cfi_endproc
```

<!--
여러 프로세스에서 같은 메모리에 접근하는 경우 컴파일러의 최적화에 따른 메모리 접근을 수행하지 않으면 문제가 발생할 수 있다.
-->

두 예시는 컴파일러가 반복문 안의 메모리 읽기를 유지하는지 보여준다.

#### 공유 메모리와 동기화

<!-- 프로세스는 일반적으로 주소 공간이 분리되므로 같은 메모리에 접근하려면 공유 메모리처럼 명시적인 설정이 필요하다. 스레드는 같은 프로세스 안에서 주소 공간을 공유한다. C에서 한 스레드가 일반 `int`나 `volatile int`에 쓰고 다른 스레드가 동기화 없이 읽으면 데이터 경쟁으로 정의되지 않은 동작이 발생한다. `volatile`은 접근의 원자성이나 스레드 간 실행 순서를 보장하지 않는다. [C11 초안 §5.1.2.4, §6.7.3](https://www.open-std.org/jtc1/sc22/wg14/www/docs/n1570.pdf) -->

같은 프로세스의 스레드는 주소 공간을 공유한다. 서로 다른 프로세스가 메모리를 공유하려면 공유 메모리 매핑 같은 설정이 필요하다. C에서는 한 스레드가 일반 `int`나 `volatile int`에 쓰고 다른 스레드가 동기화 없이 같은 객체를 읽으면 데이터 경쟁으로 정의되지 않은 동작이 발생한다. `volatile`은 원자성이나 스레드 간 동기화를 제공하지 않는다. [C11 초안 §5.1.2.4, §6.7.3](https://www.sigbus.info/n1570#5.1.2.4)

스레드 사이에서 공유 플래그를 주고받으려면 C11의 `atomic_int`와 `atomic_load()`·`atomic_store()`를 사용할 수 있다. 두 어셈블리 예제처럼 빈 루프로 값이 바뀔 때까지 반복해서 확인하는 방식을 바쁜 대기(busy-wait)라고 한다. 대기 시간이 길 수 있다면 뮤텍스와 조건 변수를 사용해 대기 스레드를 잠재울 수 있다.

### 2.2.3 스택 메모리와 힙 메모리

<!--
스택 메모리는 함수의 로컬 변수를 저장하기 위한 메모리 영역, 힙 메모리는 함수의 스코프에 의존하지 않는 메모리를 동적으로 확보하기 위한 메모리 영역이다.
-->

함수의 자동 저장 기간을 가진 지역 객체는 보통 호출 스택에 놓인다. 컴파일러는 레지스터를 쓰거나 객체의 저장 공간을 생략할 수도 있다. `malloc()`으로 동적 할당한 객체는 함수가 반환한 뒤에도 살아 있으며, `free()`로 해제할 수 있다.

<!--
```c
int fun1() {
    int a = 10;
    return 2 * fun2(a);
}

int fun2(int a) {
    int b = 20;
    return a * b;
}
```
-->

```c
int fun2(int a);

int fun1(void) {
    int a = 10;
    return 2 * fun2(a);
}

int fun2(int a) {
    int b = 20;
    return a * b;
}
```

이 예제에서 `fun1()`의 `a`는 값으로 전달되고, `fun2()`는 자신의 매개변수 `a`와 지역 변수 `b`를 곱해 200을 반환한다. `fun1()`은 여기에 2를 곱해 400을 반환한다.

<!-- 이 예제는 지역 변수와 함수 호출을 보여주며 동적 할당을 사용하지 않는다. 현대 C에서 이 순서로 컴파일하려면 `fun1` 앞에 `int fun2(int a);`를 선언해야 한다. C는 지역 변수가 반드시 물리적 스택에 놓이도록 요구하지 않으며, 컴파일러는 레지스터를 쓰거나 변수를 없앨 수 있다. -->

#### 동적 할당과 객체의 수명

[힙과 스택 예제](../src/chapter2/04_heap_and_stack/fun.c)에서 `tmp`는 함수의 지역 포인터 변수이고, `malloc()`으로 할당한 `int`는 별개의 객체다. 함수가 포인터 값을 반환하면 호출자는 그 객체를 계속 사용할 수 있고, `free()`로 객체의 수명을 끝낸다. 스레드에 객체 주소를 넘길 때도 대상 스레드의 마지막 접근까지 객체가 살아 있어야 한다.

<!-- 연결된 예제의 `fun2()` 역시 호출 전에 함수 원형이 필요하다. `malloc()`이 `NULL`을 반환할 수 있으므로 `*tmp`에 쓰기 전에 할당 성공 여부를 검사해야 한다. -->

## 2.3 Rust

### 2.3.3 소유권

#### 논리적 배경

$\Gamma\vdash\phi$는 전제들 $\Gamma$로부터 결론 $\phi$를 유도할 수 있음을 나타낸다. 다음 식은 modus ponens라는 추론 규칙이다.

$$
{A\quad A\rightarrow B\over B}
$$

전제 $A$와 $A\rightarrow B$를 사용해 $B$를 추론한다.

<!-- 원문에서 $\Gamma$와 $\phi$를 모두 논리식의 집합으로 설명했지만, 여기서는 $\Gamma$가 전제의 모음이고 $\phi$는 결론에 해당하는 하나의 논리식이다. -->

<!--
자원 이용을 제한하는 논리 체계에는 선형 논리가 있다. $\multimap$은 선형 함의를 나타낸다. 원문의 두 식은 하나의 자원 $A$를 써서 서로 다른 결과를 얻는 상황을 설명하기 위한 것이다.

$$
A, A\multimap B, A\multimap C \vdash B
$$
$$
A, A\multimap B, A\multimap C \vdash C
$$
-->

선형 논리의 `⊸`는 선형 함의를 나타낸다. 선형 전제는 추론에서 한 번씩 사용한다. 각 식은 독립적인 추론으로, 위 식에서는 `A`를 사용해 `B`를, 아래 식에서는 `A`를 사용해 `C`를 얻는다. [Cornell의 선형 논리 강의 노트](https://www.cs.cornell.edu/courses/cs6110/2019sp/lectures/lec31.pdf#page=2)

$$
A, A\multimap B \vdash B
$$

$$
A, A\multimap C \vdash C
$$

<!-- 두 식은 남는 선형 전제를 버릴 수 있다고 가정하는 형태다. 약화(weakening)를 허용하지 않는 일반적인 선형 논리에서 임의의 $A$, $B$, $C$에 대해 그대로 성립하지 않는다. 각각 $A, A\multimap B\vdash B$와 $A, A\multimap C\vdash C$로 쓰면 사용한 자원이 명확해진다. [Cornell의 선형 논리 강의 노트](https://www.cs.cornell.edu/courses/cs6110/2019sp/lectures/lec31.pdf#page=2) -->

#### 값의 이동

다음 코드는 Rust의 소유권과 move구문의 예다.

```rust
struct Apple{}
struct Gold {}
struct FullStomach {}

fn get_gold(a: Apple) -> Gold {
    Gold{}
}

fn get_full_stomach(a: Apple) -> FullStomach {
    FullStomach{}
}

fn my_func5() {
    let a = Apple{};
    let g = get_gold(a);
}
```

`Apple`은 `Copy`를 구현하지 않는다. `get_gold(a)`는 값을 넘겨받으므로 호출이 끝난 뒤 원래 변수 `a`를 `get_full_stomach(a)`에 다시 넘기면 컴파일 오류가 난다. 두 함수가 값을 읽기만 하면 인자를 `&Apple`로 받아 소유권 이동을 피할 수 있다.

### 2.3.4 라이프타임

라이프타임은 참조가 유효한 범위를 나타낸다.

<!--
```rust
struct Foo {
    val: u32
}

fn add<'a>(x: &'a Foo, y: &'a Foo) -> u32 {
    x.val + y.val
}

fn my_func6() {
    let x = Foo{val:10}

    {
        let y = Foo{val:20};
        let z = add(&x, &y);
        println("z={}", z);
    }
}
```
-->

```rust
struct Foo {
    val: u32,
}

fn add<'a>(x: &'a Foo, y: &'a Foo) -> u32 {
    x.val + y.val
}

fn my_func6() {
    let x = Foo { val: 10 };

    {
        let y = Foo { val: 20 };
        let z = add(&x, &y);
        println!("z={}", z);
    }
}
```

`'a`는 두 참조가 함께 유효한 범위를 나타낸다. `x`는 바깥 블록에서, `y`는 안쪽 블록에서 선언되지만 호출 시점에 두 참조가 모두 유효하므로 합을 구할 수 있다. 반환값 `u32`는 입력을 차용하지 않는다. [The Rust Programming Language의 라이프타임 설명](https://doc.rust-lang.org/book/ch10-03-lifetime-syntax.html)

<!-- `let x = Foo{val:10}` 끝에 세미콜론이 필요하고, 출력 줄은 `println!("z={}", z);`로 써야 한다. 라이프타임 표기 `'a`는 이 예제에서 두 참조가 호출에 필요한 공통 범위 동안 유효하다는 관계를 나타낸다. `x`와 `y`의 생존 기간이 같을 필요는 없다. 반환값 `u32`에는 두 입력을 가리키는 참조가 포함되지 않는다. [The Rust Programming Language의 라이프타임 설명](https://doc.rust-lang.org/book/ch10-03-lifetime-syntax.html) -->

### 2.3.5 차용

#### 값으로 받는 경우와 참조로 받는 경우

<!--
```rust
struct Foo {
    val: u32
}

fn add_val(x: Foo, y: Foo) -> (u32, Foo, Foo) {
    (x.val + y.val, x, y)
}

fn mul_val(x: Foo, y: Foo) -> (u32, Foo, Foo) {
    (x.val * y.val, x, y)
}

fn my_func7() {
    let x = Foo{val: 3};
    let y = Foo{val: 6};
    let (a, xn, yn) = add_val(x, y);
    let (b, _, _) = mul_val(xn, yn);
    println("a = {}, b = {}", a, b});
}
```
-->

```rust
struct Foo {
    val: u32,
}

fn add_val(x: Foo, y: Foo) -> (u32, Foo, Foo) {
    (x.val + y.val, x, y)
}

fn mul_val(x: Foo, y: Foo) -> (u32, Foo, Foo) {
    (x.val * y.val, x, y)
}

fn my_func7() {
    let x = Foo { val: 3 };
    let y = Foo { val: 6 };
    let (a, xn, yn) = add_val(x, y);
    let (b, _, _) = mul_val(xn, yn);
    println!("a = {}, b = {}", a, b);
}
```

`add_val()`은 `x`와 `y`를 값으로 받아 소유권을 이동시킨다. 호출자가 같은 값을 `mul_val()`에 다시 쓰려면 `add_val()`에서 두 값을 돌려받아 `xn`, `yn`에 바인딩해야 한다. 두 함수가 필드를 읽기만 한다면 `&Foo`를 받아 계산 결과만 반환할 수 있다.

<!-- 마지막 줄은 `println!("a = {}, b = {}", a, b);`로 고쳐야 한다. 수정하면 합계 9와 곱 18을 출력한다. -->

Rust에서 참조를 통해 값에 접근하는 것을 차용이라고 한다. 참조 이용에는 제약이 있지만 소유권을 넘기거나 값을 복사하지 않고 접근할 수 있고, 컴파일러가 참조 사용의 안전성을 검사한다.

<!-- 원문의 “고속성”은 차용 자체가 실행 속도를 보장한다는 뜻으로 읽히기 쉽다. 이 예제에서 직접 확인할 수 있는 이점은 값을 복사하거나 소유권을 반환할 필요 없이 두 계산에서 재사용할 수 있다는 점이다. -->

#### 공유 참조와 가변 참조

<!--
차용이 중요한 곳은 파괴적 대입이 가능한 객체의 경우이며 다음을 보장한다.
* 어떤 객체에 파괴적 대입을 수행할 수 있는 프로세스는 동시에 2개 이상 존재하지 않는다.
* 어떤 시각에 어떤 객체에 파괴적 대입을 수행할 수 있는 프로세스가 존재하는 경우 그 시각에는 해당 객체의 읽기 쓰기가 가능한 프로세스가 더 이상 존재하지 않는다.
-->

같은 위치를 공유 참조 `&T` 여러 개로 읽을 수 있다. 가변 참조 `&mut T`로 해당 위치를 사용하는 동안에는 원래 변수나 별도의 참조를 통해 그 위치에 접근할 수 없다. `Mutex<T>` 같은 타입은 내부 가변성을 사용해 공유 참조에서 잠금을 얻고, 잠금 가드를 통해 값을 변경할 수 있게 한다. [The Rust Programming Language의 참조와 차용](https://doc.rust-lang.org/book/ch04-02-references-and-borrowing.html)

<!-- 두 항목의 “프로세스”는 이 문맥에서 참조를 통한 접근으로 읽는 편이 정확하다. 같은 위치에 공유 참조 `&T`를 여러 개 사용할 수 있고, 그 위치를 가변 참조 `&mut T`로 사용하는 동안에는 다른 참조를 통한 접근이 제한된다. `Mutex<T>` 같은 타입은 내부 가변성을 이용해 공유 참조를 통해서도 동기화된 변경을 제공한다. [The Rust Programming Language의 참조와 차용](https://doc.rust-lang.org/book/ch04-02-references-and-borrowing.html) -->

#### Shared-nothing과의 비유

<!--
분산 컴퓨팅에서는 고효율의 계산과 고가용성을 구현하기 위해 설계 사상으로 shared-nothing이라는 것이 있다. shared-nothing은 공유 자원을 모두 가지지 못하도록 분산 시스템을 설계 및 구현 하며 Rust에서의 소유권과 차용 역시 shared-nothing에 기반한 사고방식이다.
-->

Shared-nothing은 각 노드가 자체 메모리와 저장 장치를 사용하는 분산 아키텍처다. 자원을 누가 관리하는지 명확히 한다는 점에서 Rust 소유권과 비유할 수 있다.

<!-- shared-nothing은 노드가 메모리나 저장 장치 같은 실행 자원을 직접 공유하지 않는 분산 아키텍처다. Rust의 소유권과 차용은 값과 참조의 접근 규칙이다. 누가 자원을 관리하는지 명확히 한다는 공통점은 있지만, 이를 Rust 소유권의 설계 기반으로 단정할 근거는 없다. -->

#### 재차용 예제

```rust
struct Foo{
    val: u32
}

fn my_func8() {
    let mut x = Foo{val: 10};
    {
        let a = &mut x;
        println!("a.val = {}", a.val);

        let b: &Foo = a;
        println!("b.val = {}", b.val);

        a.val = 30;
    }

    {
        let c = &x;
        println!("c.val = {}", c.val);
        println!("x.val = {}", x.val);

        println!("c.val = {}", c.val);

        println!("x.val = {}", x.val);
    }
    println!("x.val = {}", x.val);
}
```

`let b: &Foo = a;`는 `a`를 통해 공유 참조를 잠시 만드는 재차용이다. `b`의 마지막 사용은 첫 번째 블록의 `println!`이므로 그 뒤에 `a.val = 30;`으로 다시 가변 접근할 수 있다. 뒤쪽 블록에서 `c`와 `x`를 통해 번갈아 읽는 것은 둘 다 읽기 접근이므로 허용된다.


### 2.3.7 트레이트

<!--
트레이트의 주요 기능 중 Ad-Hoc polymorphism이 있다.
Ad-Hoc polymorphism은 다른 함수를 같은 함수명으로 정의하고 이용할 수 잇는 특성이다.
-->

트레이트는 타입이 제공하는 동작을 선언한다. 같은 트레이트를 여러 타입이 각자 구현할 수 있으며, 호출할 때 피연산자의 타입에 맞는 구현이 사용된다. 이는 애드혹 다형성(ad hoc polymorphism)의 한 예다.

다음은 덧셈 연산자 `+`에 대응하는 표준 라이브러리의 `Add`를 단순화한 선언이다. `RHS`는 오른쪽 피연산자의 타입이고, `Output`은 덧셈 결과의 타입이다. `RHS`를 생략하면 `Self`가 사용된다. [표준 라이브러리의 Add](https://doc.rust-lang.org/std/ops/trait.Add.html)

```rust
trait Add<RHS=Self> {
    type Output;
    fn add(self, rhs: RHS) -> Self::Output;
}
```

<!--
어떤 트레이트를 구현한 객체를 대상으로 하는 제네릭 함수는 트레이트 제약이라고 불리는 기능을 이요해서 구현한다.
```rust
fn add_3times<T>(a: T) -> T
where T: Add<Output=T> + Copy
// fn add_3times<T: Add<Output=T> + Copy>(a: T) -> T
{
    a + a + a
}
```
-->

제네릭 함수는 트레이트 제약으로 타입에 필요한 동작을 적는다. `T: Add<Output = T> + Copy`는 `T + T`의 결과가 다시 `T`이고, 각 피연산자에 같은 값 `a`를 복사해 쓸 수 있음을 뜻한다.

```rust
use std::ops::Add;

fn add_3times<T>(a: T) -> T
where
    T: Add<Output = T> + Copy,
{
    a + a + a
}
```

### 2.3.8 ? 연산자와 unwrap

<!--
```rust
let a = get(expr)?;

let a = match get(expr) {
    Some(e) => e,
    None => return None,
};

let a = match get(expr) {
    Ok(e) => e,
    Err(e) => return Err(e),
}
```
`?`연산자는 match와 return 의 문법설탕이다.
-->

#### 실패를 전파하는 `?`

`?`는 `Some(value)`나 `Ok(value)`에서 값을 꺼낸다. `None`이면 현재 함수에서 `None`을 반환하고, `Err(error)`이면 오류를 함수의 반환 타입에 맞게 `From::from(error)`로 변환해 반환한다. 함수의 반환 타입은 전파되는 실패와 호환되어야 한다. [Rust Reference의 `?` 연산자](https://doc.rust-lang.org/reference/expressions/operator-expr.html#expr.try)

다음은 `get(expr)?`를 `Option`과 `Result`에 각각 적용했을 때의 동작이다.

```rust
// Option을 반환하는 함수 안에서
let a = match get(expr) {
    Some(value) => value,
    None => return None,
};

// Result를 반환하는 함수 안에서
let a = match get(expr) {
    Ok(value) => value,
    Err(error) => return Err(From::from(error)),
};
```

<!--
```rust
let a = get(expr).unwrap();

let a = match get(expr) {
    Some(e) => e,
    None => { panic!()},
};

let a = match get(expr) {
    Ok(e) => e,
    Err(e) => { panic!()},
};
```

`unwrap`함수는 실패한 경우 프로그램을 이상 종료 시키므로 이를 이용할 때는 항상 주의해야한다. `unwrap`을 호출하더라도 코드상 명확하게 panic이 되지 않는 경우에 자주 사용하며, 그렇지 않은 경우에는 적극적으로 에러 핸들링을 해야 한다.
-->

#### 실패하면 패닉을 일으키는 `unwrap()`

`get(expr).unwrap()`은 `Some(value)`나 `Ok(value)`에서 값을 꺼내고, `None`이나 `Err(error)`에서는 패닉을 일으킨다. 패닉 전략에 따라 호출 스택을 되감거나 프로세스를 즉시 종료한다. 호출자가 처리할 실패는 `?`로 넘기고, 호출 지점에서 처리할 실패는 `match`로 분기할 수 있다. [Option::unwrap](https://doc.rust-lang.org/std/option/enum.Option.html#method.unwrap), [Result::unwrap](https://doc.rust-lang.org/std/result/enum.Result.html#method.unwrap), [Rust Reference의 패닉 설명](https://doc.rust-lang.org/reference/panic.html)

### 2.3.9 스레드

<!--
```rust
use std::thread::spawn;
fn hello() {
    println!("Hello World!");
}

fn my_func11() {
    spawn(h).join();
    let h = || prinln!("Hello World!");
    spawn(h).join();
}
-->

`thread::spawn()`은 함수나 클로저를 새 스레드에서 실행하고 `JoinHandle<T>`를 반환한다. `join()`은 스레드 종료를 기다린 뒤 정상 반환값을 `Ok(value)`로, 패닉 정보를 `Err(payload)`로 돌려준다. 핸들을 버리면 스레드는 detached 상태가 된다. [thread::spawn](https://doc.rust-lang.org/std/thread/fn.spawn.html), [JoinHandle::join](https://doc.rust-lang.org/std/thread/struct.JoinHandle.html#method.join)

```rust
use std::thread::{self, spawn};

fn hello() {
    println!("Hello World!");
}

fn my_func11() -> thread::Result<()> {
    spawn(hello).join()?;

    let h = || println!("Hello World!");
    spawn(h).join()?;

    Ok(())
}
```

첫 번째 `join()`이 성공하면 두 번째 스레드를 생성한다. 두 작업을 동시에 진행하려면 두 스레드를 먼저 생성하고 각 핸들을 `join()`한다. 이 예제에서는 작업 스레드의 패닉 정보를 `?`로 호출자에게 전달한다.
