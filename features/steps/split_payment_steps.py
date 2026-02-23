import time
import random
import re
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


# --- Steps (문구 변경 적용됨) ---

@given('더치페이 테스트를 위해 앱을 실행하고 주문하기를 찾는다')
def step_impl(context):
    # 앱 실행은 environment.py에서 되므로 패스
    pass


@when('더치페이 시나리오를 위해 주문하기에 진입한다')
def step_impl(context):
    click_if_exists(context.driver, AppiumBy.ANDROID_UIAUTOMATOR, "new UiSelector().text(\"주문하기\")")
    time.sleep(2)


@when('분할 결제를 위해 50,000원 이상 상품을 담는다')
def step_impl(context):
    driver = context.driver
    current_order_total = 0
    target_amount = 50000
    item_count = 0
    max_items_limit = 20

    while current_order_total < target_amount and item_count < max_items_limit:
        print(f"  🛒 (더치페이용) 현재 합계: {current_order_total:,}원")

        # 1. 카테고리 랜덤
        target_categories = ["빙수", "샘플 카페", "샘플 식당", "미노출", "으아아"]
        selected_category_name = random.choice(target_categories)
        category_xpath = f'//android.view.ViewGroup[@content-desc="{selected_category_name}"]'
        click_if_exists(driver, AppiumBy.XPATH, category_xpath)
        time.sleep(1)

        # 2. 상품 탐색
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

                    if "SOLD OUT" in desc_text or "품절" in desc_text or "장바구니" in desc_text:
                        continue

                    price_matches = re.findall(r'([\d,]+)(?=원|\s|$)', desc_text)
                    item_price = 0
                    if price_matches:
                        raw_price = price_matches[-1].replace(',', '')
                        if raw_price.isdigit():
                            item_price = int(raw_price)

                    if item_price == 0:
                        continue

                    target_product.click()

                    try:
                        blocking_btn = WebDriverWait(driver, 2).until(
                            EC.visibility_of_element_located((AppiumBy.XPATH, blocking_element_xpath))
                        )
                        blocking_btn.click()
                        time.sleep(1)
                        continue
                    except TimeoutException:
                        current_order_total += item_price
                        item_count += 1
                        is_success = True
                        break
                except Exception:
                    continue
        if is_success:
            time.sleep(1)
        if current_order_total >= target_amount:
            print(f"  🎉 목표 금액 달성! ({current_order_total:,}원)")
            break


@when('장바구니에서 결제하기 버튼을 누른다')
def step_impl(context):
    driver = context.driver
    click_if_exists(driver, AppiumBy.ANDROID_UIAUTOMATOR, "new UiSelector().textContains(\"장바구니\")")
    time.sleep(1)
    click_if_exists(driver, AppiumBy.ACCESSIBILITY_ID, "지금 결제하기")
    time.sleep(1)


@when('결제 수단에서 더치페이를 선택하여 3회 분할한다')
def step_impl(context):
    driver = context.driver
    print("🚀 [분할 결제] 설정 진입")

    click_if_exists(driver, AppiumBy.ANDROID_UIAUTOMATOR, "new UiSelector().text(\"더치페이\")")
    time.sleep(1)
    click_if_exists(driver, AppiumBy.ACCESSIBILITY_ID, "다음")
    time.sleep(1)
    click_if_exists(driver, AppiumBy.ANDROID_UIAUTOMATOR,
                    "new UiSelector().className(\"android.widget.ImageView\").instance(2)")
    time.sleep(1)


@when('3회 분할 결제를 진행하며 마지막에만 확인을 누른다')
def step_impl(context):
    driver = context.driver
    total_split_count = 3

    for i in range(total_split_count):
        current_round = i + 1
        is_last_round = (current_round == total_split_count)

        print(f"\n💳 [{current_round}/{total_split_count}]차 결제 진행 시작")

        if i == 0:
            click_if_exists(driver, AppiumBy.ACCESSIBILITY_ID, "카드 결제")
        else:
            time.sleep(2)
            click_if_exists(driver, AppiumBy.ACCESSIBILITY_ID, "이어서 카드 결제")

        if not is_last_round:
            print(f"  ⏳ {current_round}차 승인 처리 대기 (팝업 없음)")
            time.sleep(5)
        else:
            try:
                print("  ⏳ 최종 결제 완료 문구 대기...")
                WebDriverWait(driver, 25).until(
                    EC.visibility_of_element_located(
                        (AppiumBy.XPATH, '//android.widget.TextView[@text="결제가 완료되었습니다."]'))
                )
                print("  ✅ 최종 완료 문구 확인됨")
                click_if_exists(driver, AppiumBy.ACCESSIBILITY_ID, "확인")
            except TimeoutException:
                assert False, "❌ 최종 결제 완료 문구가 뜨지 않았습니다."


@then('더치페이 시나리오가 완료되어야 한다')
def step_impl(context):
    print("✅ 더치페이(분할결제) 테스트 성공!")