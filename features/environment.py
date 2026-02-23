import os
from datetime import datetime

import allure
from appium import webdriver
from appium.options.android import UiAutomator2Options


def before_scenario(context, scenario):
    print(f"\n🚀 시나리오 시작: {scenario.name}")

    # --- [사용자 코드 설정 적용] ---
    options = UiAutomator2Options()
    options.platform_name = "Android"
    options.automation_name = "UiAutomator2"
    options.udid = "10.10.71.147:5555"
    options.app_package = "com.payhereofflinetableorder.prd"
    options.app_activity = "com.payhereofflinetableorder.MainActivity"

    # 세션 유지 및 타임아웃 설정 (앱이 꺼지지 않게 설정됨)
    options.no_reset = True
    options.set_capability("appium:dontStopAppOnReset", True)
    options.set_capability("appium:shouldTerminateApp", False)
    options.set_capability("appium:newCommandTimeout", 300)

    appium_server_url = 'http://127.0.0.1:4723/wd/hub'

    # 드라이버 연결 및 context에 저장
    context.driver = webdriver.Remote(appium_server_url, options=options)
    context.driver.implicitly_wait(3)  # 암시적 대기 3초 추가 (권장)
    print("--- Appium 연결 성공 ---")


def after_step(context, step):
    if step.status == "failed":
        print(f"❌ 단계 실패: {step.name}")

        # 1. 기존 로컬 파일 저장 (유지)
        if not os.path.exists("screenshots"):
            os.makedirs("screenshots")

        timestamp = datetime.now().strftime("%Y%m%d_%H%M%S")
        safe_step_name = step.name.replace(" ", "_").replace('"', '').replace("'", "")
        filename = f"screenshots/FAIL_{timestamp}_{safe_step_name}.png"

        if hasattr(context, 'driver'):
            # 로컬에 파일 저장
            context.driver.save_screenshot(filename)
            print(f"📸 로컬 저장 완료: {filename}")

            # 2. [추가됨] Allure 리포트에 스크린샷 첨부
            allure.attach(
                context.driver.get_screenshot_as_png(),  # 바이너리 데이터 가져오기
                name=f"Screenshot_{safe_step_name}",  # 리포트에 표시될 이름
                attachment_type=allure.attachment_type.PNG
            )
# --- [추가됨] 실패 시 스크린샷 찍는 함수 ---
def after_step(context, step):
    if step.status == "failed":
        print(f"❌ 단계 실패: {step.name}")

        # 폴더 생성
        if not os.path.exists("screenshots"):
            os.makedirs("screenshots")

        # 파일명 생성 (특수문자 제거)
        timestamp = datetime.now().strftime("%Y%m%d_%H%M%S")
        safe_step_name = step.name.replace(" ", "_").replace('"', '').replace("'", "")
        filename = f"screenshots/FAIL_{timestamp}_{safe_step_name}.png"

        # 캡처 저장
        if hasattr(context, 'driver'):
            context.driver.save_screenshot(filename)
            print(f"📸 스크린샷 저장 완료: {filename}")


def after_scenario(context, scenario):
    print(f"🏁 시나리오 종료: {scenario.name}")

    if hasattr(context, 'driver'):
        # [중요 팁]
        # driver.quit()을 호출해도 options에 no_reset=True가 있어서 앱은 꺼지지 않습니다.
        # 하지만 Appium 서버와의 '세션'은 정리해주는 것이 반복 실행 시 안전합니다.
        # 5회 반복 시 세션이 계속 쌓이는 것을 방지하기 위해 quit()을 추천합니다.
        context.driver.quit()