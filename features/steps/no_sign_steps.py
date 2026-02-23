import time
import random
from behave import given, when, then
from appium.webdriver.common.appiumby import AppiumBy
from selenium.webdriver.support.ui import WebDriverWait
from selenium.webdriver.support import expected_conditions as EC
from selenium.common.exceptions import TimeoutException


# --- 헬퍼 함수 ---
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


# --- Steps ---




@when('5만원 미만의 상품만 골라 2개를 장바구니에 담는다')
def step_impl(context):
    driver = context.driver

    # 제공해주신 코드의 루프 로직 적용
    for i in range(2):
        print(f"  🛒 상품 담기 진행 중... ({i + 1}/2)")

        # 1. 카테고리 랜덤
        target_categories = ["빙수", "샘플 카페", "샘플 식당", "미노출", "으아아"]
        selected_category_name = random.choice(target_categories)
        print(f"🎲 랜덤 카테고리: [{selected_category_name}]")

        category_xpath = f'//android.view.ViewGroup[@content-desc="{selected_category_name}"]'
        click_if_exists(driver, AppiumBy.XPATH, category_xpath)
        time.sleep(1)

        # 2. 상품 선택 (필터링 로직 포함)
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

                    # 품절/장바구니 필터
                    if "SOLD OUT" in desc_text or "품절" in desc_text or "장바구니" in desc_text:
                        continue

                    # [핵심] 5만원 이상 제외 (제공해주신 split 로직 사용)
                    try:
                        price_part = desc_text.split(',')[-1]
                        price_clean = price_part.replace('원', '').replace(',', '').strip()
                        if price_clean.isdigit():
                            price = int(price_clean)
                            if price >= 50000:
                                print(f"  💸 가격 초과 스킵: {price:,}원")
                                continue
                    except Exception:
                        pass  # 파싱 실패 시 일단 진행 혹은 스킵

                    # 클릭
                    target_product.click()

                    # 팝업 처리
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

                except Exception:
                    continue
        else:
            print("  ⚠️ 선택 가능한 상품 없음")

        if is_success:
            time.sleep(1.5)




@when('결제 수단을 선택하고 결제를 승인한다')
def step_impl(context):
    driver = context.driver

    # 1. 결제 수단 선택 (instance 11)
    click_if_exists(driver, AppiumBy.ANDROID_UIAUTOMATOR,
                    "new UiSelector().className(\"android.view.ViewGroup\").instance(11)", timeout=5)
    click_if_exists(driver, AppiumBy.ACCESSIBILITY_ID, "다음")

    # 2. 서명/입력 등 진입 (instance 13)
    click_if_exists(driver, AppiumBy.ANDROID_UIAUTOMATOR,
                    "new UiSelector().className(\"android.view.ViewGroup\").instance(13)")

    # 3. 최종 확인 (무서명이므로 서명 그리기 로직 없이 바로 확인 클릭)
    # 5만원 미만일 경우 서명 화면이 스킵되거나, 확인만 누르면 끝나는 경우가 많음
    click_if_exists(driver, AppiumBy.ACCESSIBILITY_ID, "확인")
    time.sleep(1)


