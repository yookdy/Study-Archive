fn main() {
    // 1. 정수형(Integer)과 부동소수점(Float)
    // 타입을 명시하지 않으면 정수는 i32, 실수는 f64로 기본 추론됩니다.
    let count: i32 = 10;
    let ratio: f64 = 0.75;
    println!("count: {}, ratio: {}", count, ratio);

    // 2. 논리형(Boolean)과 문자형(Character)
    // char는 유니코드 1글자이며 작은따옴표('')를 사용합니다.
    let is_ready: bool = true;
    let grade: char = 'A';
    println!("is_ready: {}, grade: {}", is_ready, grade);

    // 3. 섀도잉(Shadowing): 같은 이름의 let으로 타입을 바꿔 재선언 가능
    let raw_value = "42";
    let parsed_value: u32 = raw_value.parse().expect("숫자 변환 실패");
    println!("parsed_value: {}", parsed_value);

    // 4. 튜플(Tuple)과 배열(Array)
    // 튜플은 서로 다른 타입을 묶고, 배열은 같은 타입의 고정 길이 시퀀스입니다.
    let pair: (&str, i32) = ("score", 95);
    let scores: [i32; 3] = [80, 90, 100];
    println!("pair: ({}, {}), scores[1]: {}", pair.0, pair.1, scores[1]);
}