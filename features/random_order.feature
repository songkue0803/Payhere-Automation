Feature: Payhere Random Order Automation

  Scenario Outline: Randomly select products and order (Cycle <cycle_number>)
    Given Appium driver is initialized and app is launched
    When I enter the order menu
    And I randomly select 3 products from valid categories
    And I proceed to "Pay Later" checkout process
    Then The order cycle should be completed successfully

    Examples: 5 Iterations
      | cycle_number |
      | 1            |
      | 2            |
      | 3            |
      | 4            |
      | 5            |