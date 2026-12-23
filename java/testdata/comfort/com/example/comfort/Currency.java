// java-kind: library
// Comfort reference file: an enum with a constructor, fields, methods and a switch over its own
// constants that has no default arm.

package com.example.comfort;

import java.math.BigDecimal;

/**
 * The currencies an order can be priced in.
 */
public enum Currency {
  EURO("EUR", 2),
  US_DOLLAR("USD", 2),
  JAPANESE_YEN("JPY", 0);

  private final String code;
  private final int decimals;

  Currency(String code, int decimals) {
    this.code = code;
    this.decimals = decimals;
  }

  /**
   * Returns the three-letter code of the currency.
   *
   * @return the ISO 4217 code
   */
  public String getCode() {
    return code;
  }

  /**
   * Tells whether the currency has a unit smaller than the main one.
   *
   * @return true if amounts have decimal places
   */
  public boolean hasMinorUnit() {
    return decimals > 0;
  }

  /**
   * Formats an amount with the code of the currency.
   *
   * @param minorUnits the amount in the smallest unit of the currency, such as cents
   * @return the amount in decimal form, a space and the code
   */
  public String formatAmount(long minorUnits) {
    BigDecimal amount = BigDecimal.valueOf(minorUnits, decimals);
    return amount.toPlainString() + " " + code;
  }

  /**
   * Describes the currency in words.
   *
   * @return the usual English name of the currency
   */
  public String describe() {
    return switch (this) {
      case EURO -> "euro";
      case US_DOLLAR -> "US dollar";
      case JAPANESE_YEN -> "yen";
    };
  }
}
