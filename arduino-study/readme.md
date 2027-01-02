## 기본 문법

* `pinMode(pin, mode)`: 지정한 디지털 핀을 출력(`OUTPUT`) 또는 입력(`INPUT`) 모드로 설정합니다.
* `digitalWrite(pin, value)`: 디지털 출력 핀에 `HIGH`(5V) 또는 `LOW`(0V) 전압을 인가합니다.
* `delay(ms)`: 밀리초(ms) 단위로 프로그램 실행을 일시 정지합니다. (`1000` = 1초)
* `setup()` / `loop()`: 전원 인가 시 1회 실행되는 초기화 함수(`setup`)와 무한 반복되는 실행 함수(`loop`)입니다.
* 브레드보드(빵판) 연결 규칙: 세로 5칸씩 내부 금속 클립으로 연결되며 중앙 홈을 기준으로 위/아래가 단절됩니다. 부품의 두 다리는 반드시 서로 다른 세로줄에 배치해야 쇼트(합선)를 방지할 수 있습니다.
* LED 전류 제한 저항 계산: 옴의 법칙($R = (V_s - V_f) / I$)을 이용해 LED에 과전류가 흐르지 않도록 직렬 저항을 계산합니다.


* `pinMode(pin, INPUT_PULLUP)`: 아두이노 내부 풀업 저항을 활성화해 입력 핀의 기본 상태를 `HIGH`(`1`)로 유지하고, 스위치가 `GND`와 연결되면 `LOW`(`0`)를 읽게 합니다.
* `digitalRead(pin)`: 지정한 디지털 입력 핀의 전압 상태를 읽어 `HIGH`(`1`) 또는 `LOW`(`0`)를 반환합니다.
* `Serial.begin(baud)`: 시리얼 통신을 시작하고 전송 속도(예: `9600`)를 설정합니다.
* `Serial.println(val)`: 시리얼 모니터에 값을 출력하고 줄을 바꿉니다.
* `if / else`: 조건식의 참/거짓에 따라 실행할 코드 블록을 분기합니다.


* `&&` (논리 AND): 두 조건이 모두 참일 때만 참(`true`)을 반환합니다.
* `!` (논리 NOT): 현재 상태(`HIGH`/`LOW`, `1`/`0`)를 반대로 반전시킵니다.
* `조건 ? 참 : 거짓` (삼항 연산자): 조건식의 참/거짓에 따라 두 값 중 하나를 선택해 반환합니다.

---

### [01_LED_blink](./01_LED_blink/README.md)

**코드 설명**
아두이노 우노의 `13번` 디지털 핀을 `OUTPUT`으로 설정하고, `1000ms`(1초) 간격으로 `HIGH`/`LOW`를 반복해 LED를 깜빡입니다.

**사용된 문법 및 부품**
* **문법:** `const int`, `setup()`, `loop()`, `pinMode()`, `digitalWrite()`, `delay()`
* **부품:** Arduino Uno, Red LED, 저항(`1kΩ`), Mini Breadboard

**결과물 및 이해**
* LED의 양극(긴 다리)을 `13번 핀`, 음극(짧은 다리)을 저항과 직렬 연결해 `GND`로 빼는 정석 회로를 구성했습니다.
* `5V` 전원 기준 LED 전압 강하(`2.0V`)를 고려하면 `1kΩ` 저항에서는 `3mA`가 흐르며, 최적 밝기를 위한 권장 저항은 `220Ω ~ 330Ω`임을 계산으로 확인했습니다.



---

### [02_button_led](./02_button_led/02readme.md)

**코드 설명**
아두이노 우노의 `2번` 디지털 핀을 `INPUT_PULLUP`으로 설정하고, 버튼이 눌렸을 때(`LOW`) `13번` 핀 LED를 켜고 뗐을 때(`HIGH`) 끕니다. 버튼 상태는 시리얼 모니터에 `0`/`1`로 출력합니다.

**사용된 문법 및 부품**
* **문법:** `const int`, `Serial.begin()`, `Serial.println()`, `pinMode(INPUT_PULLUP)`, `digitalRead()`, `if / else`, `digitalWrite()`
* **부품:** Arduino Uno, Red LED, 저항(`220Ω`), Pushbutton(6mm)

**결과물 및 이해**
* `INPUT_PULLUP`을 사용하면 외부 저항 없이도 기본 상태가 `HIGH(1)`로 유지되며, 버튼을 누르면 `GND`와 연결되어 `LOW(0)`가 됩니다.
* `2번 핀`(입력)과 `13번 핀`(출력)은 하드웨어적으로 독립되어 있으며, `digitalRead()` → `if` → `digitalWrite()` 코드를 통해 논리적으로 연동됩니다.



---

### [03_button_toggle](./03_button_toggle/03readme.md)

**코드 설명**
버튼을 누를 때마다 `13번` 핀 LED의 상태가 반전(`LOW` ↔ `HIGH`)되는 토글 스위치 코드입니다. 이전 버튼 상태(`lastButtonState`)와 현재 상태를 비교해 버튼이 처음 눌리는 순간만 감지하며, 시리얼 모니터에 `"LED ON"` / `"LED OFF"`를 출력합니다.

**사용된 문법 및 부품**
* **문법:** `&&`, `!`, 삼항 연산자(`? :`), 상태 변수(`ledState`, `lastButtonState`), `delay(50)`
* **부품:** Arduino Uno, Red LED, 저항(`220Ω`), Pushbutton(6mm), Mini Breadboard

**결과물 및 이해**
* `lastButtonState == HIGH && currentButtonState == LOW` 조건으로 버튼을 길게 눌러도 한 번만 반응하도록 구현했습니다.
* `delay(50)`으로 물리 스위치 접점에서 발생하는 미세한 떨림(채터링)을 방지했습니다.