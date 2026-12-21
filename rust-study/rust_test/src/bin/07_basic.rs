use std::num::ParseIntError;

fn main() {
    // 1. Result<T, E> 기본 처리 (match)
    // 연산이 성공하면 Ok(값), 실패하면 Err(에러)를 반환합니다.
    let ok_result = divide(10.0, 2.0);
    let err_result = divide(10.0, 0.0);

    match ok_result {
        Ok(val) => println!("나눗셈 성공: {}", val),
        Err(msg) => println!("나눗셈 실패: {}", msg),
    }

    match err_result {
        Ok(val) => println!("나눗셈 성공: {}", val),
        Err(msg) => println!("나눗셈 실패: {}", msg),
    }

    // 2. ? 연산자로 에러 전파하기
    // 내부에서 Err가 발생하면 즉시 호출한 곳으로 에러를 반환하고 종료합니다.
    match parse_and_double("21") {
        Ok(num) => println!("변환 후 2배 결과: {}", num),
        Err(e) => println!("문자열 변환 에러 발생: {}", e),
    }

    match parse_and_double("abc") {
        Ok(num) => println!("변환 후 2배 결과: {}", num),
        Err(e) => println!("문자열 변환 에러 발생: {}", e),
    }

    // 3. unwrap_or()로 에러 시 기본값 안전하게 대체
    let safe_num: i32 = "not_a_number".parse().unwrap_or(0);
    println!("기본값 대체 결과: {}", safe_num);
}

// 0으로 나누는 경우를 Err로 반환하는 함수
fn divide(a: f64, b: f64) -> Result<f64, String> {
    if b == 0.0 {
        Err(String::from("0으로 나눌 수 없습니다."))
    } else {
        Ok(a / b)
    }
}

// ? 연산자: parse()가 Ok면 값을 꺼내 다음 줄로, Err면 즉시 return Err(...) 수행
fn parse_and_double(input: &str) -> Result<i32, ParseIntError> {
    let number: i32 = input.parse()?;
    Ok(number * 2)
}