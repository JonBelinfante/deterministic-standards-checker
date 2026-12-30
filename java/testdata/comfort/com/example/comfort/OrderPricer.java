// java-kind: library
// Comfort reference file: a library class that prices an order. It shows a constant for every
// number, a nested record, Javadoc on the public API and a final field set in the constructor.

package com.example.comfort;

import java.math.BigDecimal;
import java.math.RoundingMode;
import java.util.List;
import java.util.Objects;

/**
 * Prices an order: the sum of its lines, less a discount for a large order, plus tax.
 */
public final class OrderPricer {

  private static final BigDecimal DISCOUNT_THRESHOLD = new BigDecimal("100");
  private static final BigDecimal DISCOUNT_RATE = new BigDecimal("0.10");
  private static final int MONEY_SCALE = 2;

  private final BigDecimal taxRate;

  /**
   * Creates a pricer.
   *
   * @param taxRate the tax as a fraction of the price after discount, such as 0.20
   */
  public OrderPricer(BigDecimal taxRate) {
    this.taxRate = Objects.requireNonNull(taxRate, "taxRate");
  }

  /**
   * One line of an order.
   *
   * @param description what is sold
   * @param quantity how many are sold
   * @param unitPrice the price of one
   */
  public record OrderLine(String description, int quantity, BigDecimal unitPrice) {

    /**
     * Calculates the price of the line before discount and tax.
     *
     * @return the unit price times the quantity
     */
    public BigDecimal calculateSubtotal() {
      return unitPrice.multiply(BigDecimal.valueOf(quantity));
    }
  }

  /**
   * Calculates what a customer pays for an order.
   *
   * @param lines the lines of the order
   * @return the total with discount and tax, rounded to two places
   */
  public BigDecimal calculateTotal(List<OrderLine> lines) {
    BigDecimal discounted = applyDiscount(calculateNet(lines));
    BigDecimal tax = discounted.multiply(taxRate);
    return discounted.add(tax).setScale(MONEY_SCALE, RoundingMode.HALF_UP);
  }

  private BigDecimal calculateNet(List<OrderLine> lines) {
    return lines.stream()
        .map(OrderLine::calculateSubtotal)
        .reduce(BigDecimal.ZERO, BigDecimal::add);
  }

  private BigDecimal applyDiscount(BigDecimal net) {
    if (net.compareTo(DISCOUNT_THRESHOLD) < 0) {
      return net;
    }
    return net.subtract(net.multiply(DISCOUNT_RATE));
  }
}
