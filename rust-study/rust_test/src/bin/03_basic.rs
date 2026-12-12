fn main() {
    // 1. 기본 조건문 (if / else if / else)
    // 조건식에는 괄호()를 쓰지 않으며, 반드시 bool 타입이어야 합니다.
    let score = 88;
    if score >= 90 {
        println!("등급: A");
    } else if score >= 80 {
        println!("등급: B");
    } else {
        println!("등급: C");
    }

    // 2. 표현식(Expression)으로서의 if
    // if 블록 자체를 값으로 평가해 변수에 바로 대입할 수 있습니다.
    let is_passed = if score >= 60 { true } else { false };
    println!("합격 여부: {}", is_passed);

    // 3. loop 무한 반복문과 break 값 반환
    let mut counter = 0;
    let loop_result = loop {
        counter += 1;
        if counter == 3 {
            // break 뒤에 값을 적으면 loop 전체의 반환값이 됩니다.
            break counter * 10;
        }
    };
    println!("loop 반환 결과: {}", loop_result);

    // 4. while 조건 반복문
    let mut countdown = 3;
    while countdown > 0 {
        println!("카운트다운: {}", countdown);
        countdown -= 1;
    }

    // 5. for 반복문과 범위(Range) 연산자
    // 1..=5 는 1부터 5까지(5 포함), 1..5 는 5 미포함입니다.
    for num in 1..=5 {
        if num == 2 {
            continue; // 이번 회차만 건너뜀
        }
        print!("{} ", num);
    }
    println!();

    // 배열 순회
    let nums = [10, 20, 30];
    for item in nums {
        println!("배열 요소: {}", item);
    }
}