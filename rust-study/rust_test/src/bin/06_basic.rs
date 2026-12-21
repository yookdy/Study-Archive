use std::collections::HashMap;

fn main() {
    println!("=== [1단계] Vec<i32> 생성 및 데이터 추가 ===");
    let mut scores: Vec<i32> = Vec::new();
    // [메모리] 스택: { ptr, len: 0, capacity: 0 } / 힙: 아직 할당 안 됨
    println!("초기 상태 -> {:?} (len: {}, cap: {})", scores, scores.len(), scores.capacity());

    scores.push(80);
    // [메모리] 힙에 공간이 새로 할당되고 80 저장
    println!("80 추가   -> {:?} (len: {}, cap: {})", scores, scores.len(), scores.capacity());

    scores.push(95);
    scores.push(100);
    // [메모리] 공간이 부족하면 힙에 더 큰 공간을 잡아 기존 데이터를 옮기고 95, 100 추가
    println!("95,100추가-> {:?} (len: {}, cap: {})", scores, scores.len(), scores.capacity());

    println!("\n=== [2단계] .get()으로 안전한 조회 ===");
    // scores.get(1)은 1번 인덱스 값의 불변 참조(&95)를 Some으로 감싸서 반환
    let second = scores.get(1);
    println!("scores.get(1) 반환값: {:?}", second); // Some(95)

    // 범위를 벗어나는 인덱스를 조회해도 프로그램이 죽지 않고 None 반환
    let out_of_bounds = scores.get(10);
    println!("scores.get(10) 반환값: {:?}", out_of_bounds); // None

    println!("\n=== [3단계] 가변 참조 순회 및 역참조(*)로 원본 수정 ===");
    for (idx, score) in scores.iter_mut().enumerate() {
        // score의 타입은 &mut i32 (힙에 있는 실제 숫자의 메모리 주소)
        let before = *score;
        *score += 5; // *score로 주소 안의 실제 값을 꺼내 5를 더함
        println!("인덱스 {}번: {} -> {}", idx, before, *score);
    }
    println!("수정 완료된 벡터: {:?}", scores);

    println!("\n=== [4단계] HashMap 생성 및 insert ===");
    let mut inventory = HashMap::new();
    inventory.insert(String::from("apple"), 10);
    inventory.insert(String::from("banana"), 5);
    println!("초기 해시맵: {:?}", inventory);

    println!("\n=== [5단계] entry().or_insert() 동작 ===");
    // "apple"은 이미 존재하므로 기존 값(10)의 가변 참조(&mut 10)를 바로 반환
    let apple_count = inventory.entry(String::from("apple")).or_insert(0);
    println!("apple 기존 값(참조): {}", apple_count);
    *apple_count += 3; // 원본 해시맵 안의 10이 13으로 바뀜
    println!("apple 수정 후 해시맵: {:?}", inventory);

    // "orange"는 없으므로 기본값 0이 아닌 7을 새로 삽입하고 참조 반환
    inventory.entry(String::from("orange")).or_insert(7);
    println!("orange 추가 후 해시맵: {:?}", inventory);

    println!("\n=== [6단계] if let으로 특정 키 조회 ===");
    let key = String::from("apple");
    // inventory.get(&key)는 Some(&13) 반환 -> Some(count) 패턴과 일치하므로 내부 실행
    if let Some(count) = inventory.get(&key) {
        println!("{} 재고 조회 성공: {}개", key, count);
    }
}