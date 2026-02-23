import time
import random
import re
from behave import given, when, then
from appium.webdriver.common.appiumby import AppiumBy
from selenium.webdriver.support.ui import WebDriverWait
from selenium.webdriver.support import expected_conditions as EC
from selenium.common.exceptions import TimeoutException, NoSuchElementException
from selenium.webdriver.common.action_chains import ActionChains
from selenium.webdriver.common.actions import interaction
from selenium.webdriver.common.actions.action_builder import ActionBuilder
from selenium.webdriver.common.actions.pointer_input import PointerInput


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


# --- Step Definitions ---

@given('앱이 실행되어 있고 "주문하기" 버튼이 보인다')
def step_impl(context):
    # environment.py에서 드라이버 실행됨
    pass


@when('메인 화면에서 주문하기를 시작한다')
def step_impl(context):
    click_if_exists(context.driver, AppiumBy.ANDROID_UIAUTOMATOR, "new UiSelector().text(\"주문하기\")")
    time.sleep(2)


@when('장바구니 합계가 50,000원 이상이 될 때까지 랜덤으로 상품을 담는다')
def step_impl(context):
    driver = context.driver
    current_order_total = 0
    target_amount = 50000
    item_count = 0
    max_items_limit = 20

    while current_order_total < target_amount and item_count < max_items_limit:
        print(f"  🛒 현재 합계: {current_order_total:,}원 / 목표: {target_amount:,}원 이상")

        # 1. 카테고리 랜덤 선택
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

                    # 필터링
                    if "SOLD OUT" in desc_text or "품절" in desc_text or "장바구니" in desc_text:
                        continue

                    # 가격 파싱
                    price_matches = re.findall(r'([\d,]+)(?=원|\s|$)', desc_text)
                    item_price = 0
                    if price_matches:
                        raw_price = price_matches[-1].replace(',', '')
                        if raw_price.isdigit():
                            item_price = int(raw_price)

                    if item_price == 0:
                        continue

                    # 상품 클릭
                    target_product.click()

                    # 옵션 모달(팝업) 체크
                    try:
                        blocking_btn = WebDriverWait(driver, 2).until(
                            EC.visibility_of_element_located((AppiumBy.XPATH, blocking_element_xpath))
                        )
                        print("  ⛔ 옵션 팝업 닫기")
                        blocking_btn.click()
                        time.sleep(1)
                        continue
                    except TimeoutException:
                        # 성공적으로 담김
                        current_order_total += item_price
                        item_count += 1
                        print(f"  ✅ 담기 성공: {desc_text} (+{item_price:,}원)")
                        is_success = True
                        break
                except Exception:
                    continue
        else:
            print("  ⚠️ 선택 가능한 상품 없음")

        if is_success:
            time.sleep(1)
            if current_order_total >= target_amount:
                print(f"  🎉 목표 금액 달성! ({current_order_total:,}원)")
                break


@when('장바구니로 이동하여 결제를 진행한다')
def step_impl(context):
    driver = context.driver
    print("  --- 결제 프로세스 진입 ---")
    click_if_exists(driver, AppiumBy.ANDROID_UIAUTOMATOR, "new UiSelector().textContains(\"장바구니\")")
    time.sleep(1)
    click_if_exists(driver, AppiumBy.ACCESSIBILITY_ID, "지금 결제하기")


@when('결제 수단을 선택하고 서명 입력 단계로 진입한다')
def step_impl(context):
    driver = context.driver
    # 결제 수단 선택 (instance 11)
    click_if_exists(driver, AppiumBy.ANDROID_UIAUTOMATOR,
                    "new UiSelector().className(\"android.view.ViewGroup\").instance(11)", timeout=5)
    click_if_exists(driver, AppiumBy.ACCESSIBILITY_ID, "다음")
    time.sleep(1.5)

    # 서명/입력 등 진입 (instance 13)
    click_if_exists(driver, AppiumBy.ANDROID_UIAUTOMATOR,
                    "new UiSelector().className(\"android.view.ViewGroup\").instance(13)")
    time.sleep(1)

    # 첫 번째 확인 (일시불/할부 화면 진입 전)
    click_if_exists(driver, AppiumBy.ACCESSIBILITY_ID, "확인")
    time.sleep(1)


@when('일시불 선택 후 서명을 그리고 최종 승인한다')
def step_impl(context):
    driver = context.driver
    print("  ✍️ [서명 프로세스] 시작")

    # 1. 일시불 선택 (없을 수도 있으므로 try-except)
    try:
        el3 = WebDriverWait(driver, 5).until(
            EC.visibility_of_element_located((AppiumBy.ANDROID_UIAUTOMATOR, "new UiSelector().text(\"일시불\")"))
        )
        el3.click()
        print("  ✅ '일시불' 클릭")
    except TimeoutException:
        print("  ℹ️ '일시불' 버튼 없음 (다음 진행)")

    # 2. 확인 클릭
    click_if_exists(driver, AppiumBy.ACCESSIBILITY_ID, "확인")

    # --------------------------------------------------------
    # [핵심 수정] 서명 안내 문구 대기 로직
    # --------------------------------------------------------
    try:
        print("  ⏳ '서명해 주세요.' 화면 대기 중...")
        WebDriverWait(driver, 10).until(
            EC.visibility_of_element_located((AppiumBy.XPATH, '//android.widget.TextView[@text="서명해 주세요."]'))
        )
        print("  ✅ '서명해 주세요.' 문구 확인됨 -> 서명 시작")
    except TimeoutException:
        print("  ⚠️ '서명해 주세요.' 문구 미발견 (테스트 계속 진행 시도)")

    time.sleep(1.5)  # 화면 렌더링 안정화

    # 3. 서명 그리기 (ActionChains)
    try:
        actions = ActionChains(driver)
        actions.w3c_actions = ActionBuilder(driver, mouse=PointerInput(interaction.POINTER_TOUCH, "touch"))
        actions.w3c_actions.pointer_action.move_to_location(698, 650)
        actions.w3c_actions.pointer_action.pointer_down()
        actions.w3c_actions.pointer_action.move_to_location(1130, 515)
        actions.w3c_actions.pointer_action.release()
        actions.perform()
        print("  ✍️ 서명 그리기 완료")
    except Exception as e:
        print(f"  ❌ 서명 그리기 실패: {e}")

    time.sleep(1)

    # 4. 서명 후 최종 확인
    click_if_exists(driver, AppiumBy.ACCESSIBILITY_ID, "확인")


@then('"결제가 완료되었습니다" 문구가 노출되어야 한다')
def step_impl(context):
    driver = context.driver
    try:
        print("  ⏳ 결제 완료 화면 대기 중...")
        WebDriverWait(driver, 25).until(
            EC.visibility_of_element_located((AppiumBy.XPATH, '//android.widget.TextView[@text="결제가 완료되었습니다."]'))
        )
        print("  ✅ 테스트 통과: '결제가 완료되었습니다.' 문구 확인됨!")

        # 완료 팝업 닫기
        click_if_exists(driver, AppiumBy.ACCESSIBILITY_ID, "확인")

    except TimeoutException:
        assert False, "❌ 테스트 실패: 25초 내에 결제 완료 문구가 뜨지 않았습니다."