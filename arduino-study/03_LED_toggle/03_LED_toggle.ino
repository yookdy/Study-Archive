const int buttonPin = 2;
const int ledPin = 13;

int ledState = LOW;         // 현재 LED 상태 저장
int lastButtonState = HIGH; // 이전 루프의 버튼 상태 (INPUT_PULLUP 기본값 HIGH)

void setup() {
  Serial.begin(9600);
  pinMode(buttonPin, INPUT_PULLUP);
  pinMode(ledPin, OUTPUT);
  digitalWrite(ledPin, ledState);
}

void loop() {
  int currentButtonState = digitalRead(buttonPin);

  // 버튼이 '안 눌림(HIGH)'에서 '눌림(LOW)'으로 바뀌는 순간만 감지
  if (lastButtonState == HIGH && currentButtonState == LOW) {
    ledState = !ledState;              // 상태 반전 (LOW ↔ HIGH)
    digitalWrite(ledPin, ledState);
    Serial.println(ledState == HIGH ? "LED ON" : "LED OFF");
    delay(50);                         // 채터링(바운싱) 방지
  }

  lastButtonState = currentButtonState; // 다음 루프를 위해 현재 상태 저장
}