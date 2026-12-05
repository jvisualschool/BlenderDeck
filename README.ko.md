# Blender Deck

[English](README.md) | **한국어**

Blender Deck은 Mac에서 Blender를 조작하는 16버튼 USB 터치 패드입니다. 한 손은 마우스에 둔 채 다른 손으로 앞뒷면을 번갈아 보고, 모델 주위를 돌거나 셰이딩을 바꿀 수 있습니다. 타임라인 재생과 현재 프레임 렌더링도 한 번의 터치로 실행합니다. 왼쪽 세 열은 익숙한 넘패드 배열을 따릅니다. 4인치 화면이라 검지 하나로 네 줄의 버튼을 모두 누를 수 있습니다.

<a href="docs/images/blender-deck.jpg"><img src="docs/images/blender-deck.jpg" width="500" alt="USB로 연결한 실제 Blender Deck에 터치 버튼 16개가 표시된 모습"></a>

사진은 실제 사용 중인 보드입니다. 단독판에서는 오른쪽 위에 USB 연결 상태가 표시됩니다. 왼쪽 위 블렌더 로고를 누르면 첫 화면으로 돌아갑니다.

**[▶ YouTube에서 38초 데모 보기](https://youtu.be/ZAAMcYwI5RE)**

[![YouTube에서 Blender Deck 데모 재생](https://i.ytimg.com/vi/ZAAMcYwI5RE/maxresdefault.jpg)](https://youtu.be/ZAAMcYwI5RE)

덱의 버튼과 실제 Blender 화면을 나란히 보면서, 반투명 와이어를 켠 수잔의 앞뒤 전환, 궤도 회전, 카메라 뷰 진입을 확인할 수 있습니다. 배경음악은 *Four Corners*입니다.

<details>
<summary>단독판의 첫 화면과 버튼 배치 보기</summary>

![Blender Deck ver1.0 첫 화면](blender-home.png)

![Blender Deck 단독판 버튼 배치](패드%20배치.png)

</details>

## 사용 방법

펌웨어가 설치된 보드를 USB **데이터 케이블**로 연결하고 Blender를 엽니다. **USB** 옆 점이 하늘색으로 바뀌면 Blender 창을 활성화하고 조작할 3D 뷰포트 위에 포인터를 놓습니다. 버튼을 터치하면 테두리가 잠깐 밝아지고 동작이 한 번 실행됩니다. Blender의 **Emulate Numpad** 설정은 꺼 두어도 됩니다.

### 버튼 안내

패드의 왼쪽에서 오른쪽으로, 한 줄씩 읽는 순서입니다. 단축키는 Blender 기본 키맵 기준입니다.

| 줄 | 버튼 | Blender에서의 동작 |
| --- | --- | --- |
| 1 | **Top** | 처음 누르면 위에서, 다시 누르면 아래에서 봅니다. 한 번 더 누르면 위에서 보기로 돌아갑니다. |
| 1 | **Orbit Up** | 현재 회전 중심을 기준으로 뷰를 위로 한 단계 회전합니다. 넘패드 8과 같습니다. |
| 1 | **Viewport** | Wireframe → Solid → Material Preview → Rendered → Wireframe 순으로 전환합니다. |
| 1 | **Play Ani** | 타임라인을 재생합니다. 다시 누르면 재생 중이던 프레임에서 멈춥니다. |
| 2 | **Orbit Left** | 뷰를 왼쪽으로 한 단계 회전합니다. 넘패드 4와 같습니다. |
| 2 | **Projection** | 원근 투영과 직교 투영을 전환합니다. 넘패드 5와 같습니다. |
| 2 | **Orbit Right** | 뷰를 오른쪽으로 한 단계 회전합니다. 넘패드 6과 같습니다. |
| 2 | **Side Bar** | Blender의 `N` 키처럼 3D 뷰포트 오른쪽 사이드바를 열거나 닫습니다. |
| 3 | **Front** | 정면과 후면을 번갈아 봅니다. |
| 3 | **Orbit Down** | 뷰를 아래로 한 단계 회전합니다. 넘패드 2와 같습니다. |
| 3 | **Right** | 오른쪽과 왼쪽 측면을 번갈아 봅니다. |
| 3 | **Frame All** | 보이는 오브젝트 전체가 뷰포트에 들어오도록 화면을 맞춥니다. Home 키와 같습니다. |
| 4 | **Camera** | 활성 카메라 뷰에 들어가거나 빠져나옵니다. 넘패드 0과 같습니다. |
| 4 | **Local View** | 현재 뷰포트에서 선택한 오브젝트만 따로 봅니다. 다시 누르면 주변 장면도 함께 표시합니다. |
| 4 | **Focus** | 선택한 부분이 화면에 들어오도록 맞춥니다. 큰 모델의 작은 부품을 중심으로 돌려볼 때 유용합니다. 넘패드 소수점 키와 같습니다. |
| 4 | **Render** | 활성 카메라와 장면의 렌더 설정을 사용해 현재 프레임 한 장을 렌더링합니다. |

**반대 방향 보기.** 같은 뷰포트에서 같은 축 버튼을 연달아 누르면 반대편을 봅니다. 양방향 회전 속도는 Blender의 Smooth View 설정을 따릅니다. 회전, 카메라 출입, 전체 보기와 선택 보기는 Blender의 기본 이동을 사용합니다. 원근과 직교 전환, 로컬 뷰 출입 시에는 이전 화면이 같은 설정 시간 동안 새 화면으로 부드럽게 바뀝니다. 중간에 다른 패드 버튼을 누르면 다음 축 버튼은 표기된 방향부터 시작합니다. Mac에서 Control을 누른 채 **Top**, **Front**, **Right**를 터치해도 각각 아래, 후면, 왼쪽을 바로 볼 수 있습니다.

**셰이딩 전환.** **Viewport** 버튼은 포인터가 있는 뷰포트의 현재 표시 모드를 읽습니다. Blender 상단에서 직접 Material Preview를 선택했더라도 다음 터치는 Rendered로 넘어갑니다. **Render** 버튼은 현재 프레임의 렌더 결과를 별도로 만듭니다.

## 하드웨어와 소프트웨어

| 구성 | 확인한 사양 |
| --- | --- |
| 터치 보드 | GUITION ESP32-4848S040C_I, ESP32-S3, 16 MB 플래시, OPI PSRAM |
| 화면과 터치 | 480 × 480 ST7701S RGB 패널, GT911 정전식 터치 |
| USB | 보드 내장 CH340 USB 시리얼 브리지, 115200 baud |
| Mac | macOS용 Blender 5.3, `clang`을 포함한 Xcode Command Line Tools |
| 펌웨어 도구 | Arduino CLI, Espressif ESP32 코어 3.3.3, GFX Library for Arduino 1.6.5 |

### AliExpress에서 보드 찾기

먼저 `GUITION ESP32-4848S040C_I`로 검색하세요. 판매자가 모델명 뒷부분을 생략했다면 `ESP32-4848S040 4 inch 480x480 capacitive touch`로 검색하면 됩니다. 옵션에서 **4인치 정전식 터치**를 선택하고, 모델명과 ST7701S 화면, GT911 터치 컨트롤러, 16 MB 플래시를 위 표와 대조하세요. 펌웨어가 이 보드의 핀 배선을 사용합니다.

[원래 AliExpress 상품](https://ko.aliexpress.com/item/1005008214679682.html) | [AliExpress에서 모델명 검색](https://ko.aliexpress.com/w/wholesale-esp32-4848s040.html) | [GUITION 제조사 사양](https://www.guition.com/esp32-display-module/esphome-screen)

ESP32가 USB로 버튼 신호를 보내면 Blender 시작 모듈이 신호를 읽고, 작은 Cocoa 라이브러리가 활성 Blender 창에 키 입력을 전달합니다. 케이블을 뽑았다 다시 꽂으면 모듈이 보드에 재연결합니다. 화면은 8 MHz 픽셀 클록에서 정적 프레임버퍼를 읽으며, 화면과 터치 좌표는 함께 시계 방향으로 90도 회전합니다.

## 설치

저장소를 내려받거나 복제한 뒤 macOS 터미널에서 프로젝트 폴더로 이동합니다. 보드에 이미 Blender Deck 화면이 표시되면 **Blender 모듈 설치**부터 진행하면 됩니다.

### 1. 펌웨어 빌드와 업로드

**완성 펌웨어로 설치하기.** [v1.0.0 릴리스](https://github.com/jvisualschool/BlenderDeck/releases/tag/v1.0.0)에서 `BlenderDeck-v1.0.0-firmware.bin`을 내려받으세요. 위 보드용 전체 플래시 이미지입니다. 먼저 Blender와 시리얼 모니터를 종료하세요. 이미지를 쓰면 보드의 플래시 내용이 교체되므로 보관할 데이터는 먼저 백업하세요. esptool 5를 설치한 다음, 보드를 뽑았다 다시 꽂아 포트 이름을 확인하고 다운로드 폴더에서 아래 명령을 실행하세요. 설치가 끝나면 2단계로 넘어갑니다.

```sh
ls /dev/cu.*
DECK_PORT="/dev/cu.wchusbserialXXXXX"
esptool --chip esp32s3 --port "$DECK_PORT" write-flash 0x0 BlenderDeck-v1.0.0-firmware.bin
```

**소스에서 빌드하기.** USB 데이터 케이블과 Arduino CLI를 준비합니다. Blender와 시리얼 모니터를 종료해 포트를 비웁니다. 업로드하면 보드의 기존 펌웨어를 교체하므로 나중에 복원할 예정이면 먼저 백업합니다. 펌웨어는 위 표에 적힌 보드 모델의 핀 배선을 사용합니다.

```sh
DECK_INDEX="https://espressif.github.io/arduino-esp32/package_esp32_index.json"
arduino-cli core update-index --additional-urls "$DECK_INDEX"
arduino-cli core install esp32:esp32@3.3.3 --additional-urls "$DECK_INDEX"
arduino-cli lib install "GFX Library for Arduino@1.6.5"

DECK_BOARD="esp32:esp32:esp32s3:FlashSize=16M,PartitionScheme=huge_app,PSRAM=opi,USBMode=hwcdc,CDCOnBoot=default"
arduino-cli compile --fqbn "$DECK_BOARD" --build-path "$PWD/build" Viewpad
arduino-cli board list
```

`board list` 결과에서 보드의 **Port** 값을 확인합니다. 아래 예시 포트를 확인한 값으로 바꾸고, 같은 터미널에서 업로드합니다.

```sh
DECK_PORT="/dev/cu.wchusbserialXXXXX"
arduino-cli upload --port "$DECK_PORT" --fqbn "$DECK_BOARD" --input-dir "$PWD/build" Viewpad
```

처음에는 블렌더 로고가 나타납니다. 화면을 누르면 네 줄의 버튼이 열립니다. Blender 모듈이 연결될 때까지 USB 표시등은 회색입니다. [Espressif 보드 패키지](https://docs.espressif.com/projects/arduino-esp32/en/latest/installing.html) | [Arduino GFX](https://github.com/moononournation/Arduino_GFX)

### 2. Blender 모듈 설치

Mac에서 키 입력 라이브러리를 빌드합니다. 아래 명령은 필요한 파일을 Blender 5.3의 사용자 시작 스크립트 폴더에 설치합니다.

```sh
clang -fobjc-arc -Os -Wall -Wextra -framework Cocoa -dynamiclib native_keys.m -o blender_viewpad_usb/native_keys.dylib

DECK_STARTUP="$HOME/Library/Application Support/Blender/5.3/scripts/startup/blender_viewpad_usb"
mkdir -p "$DECK_STARTUP"
install -m 644 blender_viewpad_usb/__init__.py blender_viewpad_usb/view_transition.py blender_viewpad_usb/native_keys.dylib "$DECK_STARTUP/"
```

Blender를 실행하고 USB 표시등이 하늘색으로 바뀌면 3D 뷰포트 위에 포인터를 놓습니다. **Front**를 두 번 눌러 정면과 후면이 차례로 보이는지 확인합니다. **Side Bar**를 두 번 누르면 사이드바가 열렸다 닫힙니다.

### 문제 해결

| 증상 | 확인할 항목 |
| --- | --- |
| 화면은 켜지는데 포트가 보이지 않음 | 데이터 전송이 되는 USB 케이블을 사용합니다. 보드를 뽑기 전후의 `arduino-cli board list` 결과를 비교합니다. |
| 포트는 보이는데 USB 표시등이 계속 회색임 | 다른 Blender 인스턴스와 시리얼 모니터를 닫습니다. 모듈은 지정된 포트를 먼저 시도하고, `/dev/cu.wchusbserial*` 장치가 하나면 자동 선택합니다. 포트 이름이 다르거나 USB 어댑터가 여러 개면 `blender_viewpad_usb/__init__.py`의 `KNOWN_PORT`를 실제 경로로 바꾸고 모듈을 다시 설치한 뒤 Blender를 재시작합니다. |
| 표시등은 하늘색인데 뷰 버튼이 다르게 동작함 | Blender 창을 활성화하고 조작하려는 3D 뷰포트 위에 포인터를 놓습니다. 일반 단축키는 포인터 아래의 편집기와 Blender 키맵을 따릅니다. |
| Blender 시작 모듈이 로드되지 않음 | 실행한 Blender 버전의 시작 폴더에 `__init__.py`, `view_transition.py`와 `native_keys.dylib`가 함께 있는지 확인합니다. 라이브러리를 빌드한 아키텍처가 Blender와 일치해야 합니다. |

## 프로젝트 파일

| 파일 | 역할 |
| --- | --- |
| [Viewpad/Viewpad.ino](Viewpad/Viewpad.ino) | 화면과 터치 초기화, 터치 피드백, USB 통신을 처리합니다. |
| [Viewpad/artwork.h](Viewpad/artwork.h) | 펌웨어에 포함되는 화면 이미지와 16개 터치 영역입니다. 바로 빌드할 수 있도록 저장소에 포함했습니다. |
| [blender_viewpad_usb/__init__.py](blender_viewpad_usb/__init__.py) | 포트를 찾고 재연결하며 Blender 동작을 실행합니다. |
| [native_keys.m](native_keys.m) | macOS에서 Cocoa 키 이벤트를 전달합니다. |
| [tools/artwork.py](tools/artwork.py) | UI 이미지와 펌웨어 헤더를 생성합니다. 라벨, 아이콘, 위치를 수정한 뒤 macOS에서 Python과 Pillow로 실행하고 펌웨어를 다시 빌드해 업로드합니다. |
| [tools/check_input.py](tools/check_input.py) | 별도 Blender 창에서 가상 시리얼 포트로 16개 버튼을 검사합니다. 재생, 사이드바, 셰이딩 전환과 한 프레임 렌더 완료까지 확인합니다. |

헤더의 주황색 심볼은 Blender 프로젝트의 앱 아이콘입니다. [Blender 원본 아이콘](https://github.com/blender/blender/blob/main/release/freedesktop/icons/scalable/apps/blender.svg)
