const int LED_PIN = 13; // LED가 연결된 디지털 핀 번호 13번

void setup() {
  // 13번 핀을 출력(OUTPUT) 모드로 설정 (전원 인가 시 1회 실행)
  pinMode(LED_PIN, OUTPUT);
}

void loop() {
  digitalWrite(LED_PIN, HIGH); // 13번 핀에 5V 인가 (LED 켜짐)
  delay(1000);                 // 1000ms(1초) 대기

  digitalWrite(LED_PIN, LOW);  // 13번 핀에 0V 인가 (LED 꺼짐)
  delay(1000);                 // 1초 대기
}