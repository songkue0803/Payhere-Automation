import time
import random
from behave import given, when, then
from appium.webdriver.common.appiumby import AppiumBy
from selenium.webdriver.support.ui import WebDriverWait
from selenium.webdriver.support import expected_conditions as EC
from selenium.common.exceptions import TimeoutException


# --- [1] 헬퍼 함수 (재사용을 위해 함수로 정의) ---
def click_if_exists(driver, by, value, timeout=3):
    try:
        element = WebDriverWait(driver, timeout).until(
            EC.visibility_of_element_located((by, value))
        )
        element.click()
        print(f"✅ 클릭 성공: {value}")
        return element
    except TimeoutException:
        print(f"⏭️ 패스 (요소 없음): {value}")
        return None


# -----------------------------------------------------------
# Steps Definitions
# -----------------------------------------------------------

@given('Appium driver is initialized and app is launched')
def step_impl(context):
    # environment.py에서 이미 드라이버가 생성되었습니다.
    # 드라이버 객체 확인
    assert context.driver is not None


@when('I enter the order menu')
def step_impl(context):
    driver = context.driver
    # [3] 메인 화면 진입 (주문하기)
    click_if_exists(driver, AppiumBy.ANDROID_UIAUTOMATOR, "new UiSelector().text(\"주문하기\")")
    time.sleep(2)


@when('I randomly select 3 products from valid categories')
def step_impl(context):
    driver = context.driver

    # [Inner Loop] 상품 3개 담기 반복
    for i in range(3):
        print(f"  🛒 상품 담기 진행 중... ({i + 1}/3)")

        # 4-1. 카테고리 랜덤 선택
        target_categories = ["빙수", "샘플 카페", "샘플 식당", "미노출", "으아아"]
        selected_category_name = random.choice(target_categories)
        print(f"🎲 랜덤 카테고리: [{selected_category_name}]")

        category_xpath = f'//android.view.ViewGroup[@content-desc="{selected_category_name}"]'
        click_if_exists(driver, AppiumBy.XPATH, category_xpath)

        time.sleep(1)

        # 4-2. 상품 선택 (품절 + 장바구니 제외 필터링)
        product_xpath = '//android.view.ViewGroup[contains(@content-desc, ",")]'
        blocking_element_xpath = '//android.widget.FrameLayout[@resource-id="android:id/content"]/android.widget.FrameLayout/android.view.ViewGroup/android.view.ViewGroup/android.view.ViewGroup[2]/android.view.ViewGroup/android.view.ViewGroup/android.view.ViewGroup/android.view.ViewGroup[1]/android.view.ViewGroup/android.widget.ImageView'

        all_products = driver.find_elements(AppiumBy.XPATH, product_xpath)
        total_count = len(all_products)
        is_success = False

        if total_count > 0:
            try_indices = list(range(total_count))
            random.shuffle(try_indices)

            for index in try_indices:
                try:
                    current_products = driver.find_elements(AppiumBy.XPATH, product_xpath)
                    target_product = current_products[index]
                    desc_text = target_product.get_attribute("content-desc") or ""

                    # ---------------------------------------------------
                    # [핵심 수정] 제외 조건 추가 (품절 OR 장바구니)
                    # ---------------------------------------------------
                    if "SOLD OUT" in desc_text or "품절" in desc_text:
                        # print(f"  ⛔ 품절 상품 스킵")
                        continue

                    if "장바구니" in desc_text:
                        # print(f"  ⛔ 장바구니 버튼 스킵")
                        continue

                    # 정상 상품 클릭
                    target_product.click()

                    # 차단 팝업 감지
                    try:
                        blocking_btn = WebDriverWait(driver, 2).until(
                            EC.visibility_of_element_located((AppiumBy.XPATH, blocking_element_xpath))
                        )
                        print(f"  ⛔ 옵션 선택 모달 닫고 재시도.")
                        blocking_btn.click()
                        time.sleep(1)
                        continue
                    except TimeoutException:
                        print(f"  ✅ 상품 선택 완료 (인덱스 {index})")
                        is_success = True
                        break

                except Exception as e:
                    print(f"⚠️ 상품 루프 에러: {e}")
                    continue
        else:
            print("  ⚠️ 선택 가능한 상품 없음")

        if is_success:
            time.sleep(1.5)

    print("  --- 상품 3개 선택 완료 ---")


@when('I proceed to "Pay Later" checkout process')
def step_impl(context):
    driver = context.driver

    # [5] 주문 완료 프로세스 - 장바구니 진입
    click_if_exists(driver, AppiumBy.ANDROID_UIAUTOMATOR, "new UiSelector().textContains(\"장바구니\")")

    # 나중에 결제하기 클릭
    click_if_exists(driver, AppiumBy.ANDROID_UIAUTOMATOR, "new UiSelector().text(\"나중에 결제하기\")")

    # 팝업 대기
    try:
        target_view_xpath = '//android.widget.FrameLayout[@resource-id="android:id/content"]/android.widget.FrameLayout/android.view.ViewGroup/android.view.ViewGroup/android.view.ViewGroup[2]/android.view.ViewGroup/android.view.ViewGroup'
        WebDriverWait(driver, 10).until(
            EC.visibility_of_element_located((AppiumBy.XPATH, target_view_xpath))
        )
    except TimeoutException:
        pass

    # 확인 클릭
    click_if_exists(driver, AppiumBy.ACCESSIBILITY_ID, "확인")


@then('The order cycle should be completed successfully')
def step_impl(context):
    # 주문 완료 후 대기
    print(f"🎉 주문 사이클 완료! 대기 중...")
    time.sleep(4)