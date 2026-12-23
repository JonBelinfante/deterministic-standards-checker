// java-kind: library
// A library whose package is not the folder it sits in.

package com.example.billing;

import java.math.BigDecimal;

/**
 * Works out the tax of an amount.
 */
public final class Struct009WrongFolder {

  private static final BigDecimal TAX_RATE = new BigDecimal("0.20");

  /**
   * Works out the tax of an amount.
   *
   * @param amount the amount before tax
   * @return the tax
   */
  public static BigDecimal calculateTax(BigDecimal amount) {
    return amount.multiply(TAX_RATE);
  }
}
