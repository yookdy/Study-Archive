use std::collections::HashMap;

fn main() {
    // 1. 벡터(Vec<T>): 크기가 가변적인 힙(Heap) 메모리 배열
    let mut scores: Vec<i32> = Vec::new();
    scores.push(80);
    scores.push(95);
    scores.push(100);

    // vec! 매크로로 초기값과 함께 간편하게 생성 가능
    let mut tags = vec!["rust", "study"];
    tags.push("collections");

    // 안전한 요소 접근: .get()은 Option<&T>를 반환해 인덱스 초과 패닉을 방지합니다.
    match scores.get(1) {
        Some(score) => println!("두 번째 점수: {}", score),
        None => println!("해당 인덱스에 점수가 없습니다."),
    }

    // 가변 참조로 순회하며 각 요소 값 수정하기 (*는 역참조 연산자)
    for score in &mut scores {
        *score += 5;
    }
    println!("보정된 점수 목록: {:?}", scores);

    // 2. 해시맵(HashMap<K, V>): 키(Key)와 값(Value)을 쌍으로 저장
    let mut inventory = HashMap::new();
    inventory.insert(String::from("apple"), 10);
    inventory.insert(String::from("banana"), 5);

    // .entry().or_insert(): 키가 없을 때만 기본값을 삽입하고 가변 참조 반환
    let apple_count = inventory.entry(String::from("apple")).or_insert(0);
    *apple_count += 3;
    inventory.entry(String::from("orange")).or_insert(7);

    // 키로 값 조회하기 (.get()은 Option<&V> 반환)
    let key = String::from("apple");
    if let Some(count) = inventory.get(&key) {
        println!("{} 재고: {}개", key, count);
    }

    // 해시맵 전체 순회
    println!("전체 재고 현황:");
    for (item, count) in &inventory {
        println!("  - {}: {}개", item, count);
    }
}