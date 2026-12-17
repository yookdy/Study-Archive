// 1. 구조체(Struct) 정의: 관련된 데이터를 하나의 커스텀 타입으로 묶음
struct User {
    username: String,
    level: u32,
    active: bool,
}

// 구조체에 메서드(Method) 구현
impl User {
    fn introduce(&self) {
        println!(
            "사용자: {}, 레벨: {}, 활성 상태: {}",
            self.username, self.level, self.active
        );
    }
}

// 2. 열거형(Enum) 정의: 가질 수 있는 상태들을 명시적으로 나열
// 각 항목(Variant)에 서로 다른 데이터를 함께 담을 수 있습니다.
enum Command {
    Start,
    Move { x: i32, y: i32 },
    Stop,
}

fn main() {
    // 구조체 인스턴스 생성 및 메서드 호출
    let user = User {
        username: String::from("rustacean"),
        level: 5,
        active: true,
    };
    user.introduce();

    // 열거형과 match 패턴 매칭
    let cmd = Command::Move { x: 10, y: 20 };
    match cmd {
        Command::Start => println!("동작을 시작합니다."),
        Command::Move { x, y } => println!("좌표 ({}, {})로 이동합니다.", x, y),
        Command::Stop => println!("동작을 멈춥니다."),
    }

    // 3. Option<T> 열거형과 match: Rust에서 null 대신 값의 유무를 안전하게 처리
    let some_number: Option<i32> = Some(42);
    let no_number: Option<i32> = None;

    check_value(some_number);
    check_value(no_number);
}

fn check_value(val: Option<i32>) {
    match val {
        Some(n) => println!("값이 존재합니다: {}", n),
        None => println!("값이 없습니다 (None)."),
    }
}