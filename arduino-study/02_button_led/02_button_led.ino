const int buttonPin = 2; // 버튼 입력용 핀
const int ledPin = 13;   // LED 출력용 핀

void setup() {
  Serial.begin(9600);               // 시리얼 모니터 출력용 통신 시작 (추가)
  pinMode(buttonPin, INPUT_PULLUP); // 2번 핀: 버튼 입력 (내부 풀업 저항 사용)
  pinMode(ledPin, OUTPUT);          // 13번 핀: LED 출력
}

void loop() {
  int state = digitalRead(buttonPin);
  Serial.println(state);            // 버튼 안 누르면 1, 누르면 0

  if (state == LOW) {
    digitalWrite(ledPin, HIGH);     // 눌리면 LED 켜짐
  } else {
    digitalWrite(ledPin, LOW);      // 떼면 LED 꺼짐
  }
}