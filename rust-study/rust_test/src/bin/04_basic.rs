fn main() {
    // 1. 스택(Stack) 데이터 복사 (Copy 트레이트)
    // 정수(i32)처럼 크기가 고정된 기본 타입은 대입 시 값이 복사되므로 둘 다 유효합니다.
    let x = 10;
    let y = x;
    println!("스택 복사 -> x: {}, y: {}", x, y);

    // 2. 힙(Heap) 데이터 소유권 이동 (Move)
    // String은 힙 메모리에 저장되므로 대입 시 소유권이 s2로 이동하고 s1은 무효화됩니다.
    let s1 = String::from("hello");
    let s2 = s1;
    // println!("{}", s1); // 에러: s1의 소유권이 이미 s2로 이동했기 때문에 사용 불가
    println!("소유권 이동 -> s2: {}", s2);

    // 3. 깊은 복사 (clone)
    // 힙 데이터까지 통째로 복제하려면 .clone() 메서드를 명시적으로 호출합니다.
    let s3 = s2.clone();
    println!("깊은 복사 -> s2: {}, s3: {}", s2, s3);

    // 4. 불변 참조와 빌림 (Immutable Borrowing: &)
    // 소유권을 넘기지 않고 읽기 권한만 빌려줍니다. (여러 개 동시 대여 가능)
    let len = calculate_length(&s3);
    println!("불변 빌림 -> '{}'의 길이: {}", s3, len);

    // 5. 가변 참조와 빌림 (Mutable Borrowing: &mut)
    // 원본 데이터를 수정할 수 있도록 빌려줍니다. (동일 스코프 내 동시에 단 1개만 허용)
    let mut message = String::from("Rust");
    append_world(&mut message);
    println!("가변 빌림 -> 수정된 문자열: {}", message);
}

// &String 타입을 매개변수로 받아 소유권 없이 길이만 계산하는 함수
fn calculate_length(s: &String) -> usize {
    s.len()
}

// &mut String 타입을 매개변수로 받아 원본 문자열을 수정하는 함수
fn append_world(s: &mut String) {
    s.push_str(", World!");
}