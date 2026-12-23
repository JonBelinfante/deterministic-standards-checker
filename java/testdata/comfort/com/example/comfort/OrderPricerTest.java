// java-kind: test
// Comfort reference file: the tests of OrderPricer. It shows test names with an underscore and
// no main, and the same layout rules as the code it tests.

package com.example.comfort;

import static org.junit.jupiter.api.Assertions.assertEquals;

import java.math.BigDecimal;
import java.util.List;
import org.junit.jupiter.api.Test;

final class OrderPricerTest {

  private final OrderPricer pricer = new OrderPricer(new BigDecimal("0.20"));

  @Test
  void calculateTotal_addsTaxToASmallOrder() {
    OrderPricer.OrderLine line = new OrderPricer.OrderLine("pen", 3, new BigDecimal("2.50"));
    BigDecimal total = pricer.calculateTotal(List.of(line));
    assertEquals(new BigDecimal("9.00"), total);
  }

  @Test
  void calculateTotal_takesTenPercentOffALargeOrder() {
    OrderPricer.OrderLine line = new OrderPricer.OrderLine("desk", 4, new BigDecimal("30.00"));
    BigDecimal total = pricer.calculateTotal(List.of(line));
    assertEquals(new BigDecimal("129.60"), total);
  }

  @Test
  void calculateTotal_isZeroForAnOrderWithNoLines() {
    BigDecimal total = pricer.calculateTotal(List.of());
    assertEquals(new BigDecimal("0.00"), total);
  }
}
